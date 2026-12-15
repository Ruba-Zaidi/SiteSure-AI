import math
import statistics


# With fewer records than this, a machine-learning model would mostly
# memorise the small sample, so SiteSure uses simple statistical checks.
MINIMUM_ML_RECORDS = 12


def _is_valid_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


def detect_dimension_anomalies(measurements):
    """Check for missing, invalid or zero measurement values."""
    results = []

    for measurement in measurements:
        reasons = []

        for dimension in ["length", "width", "height"]:
            value = measurement.get(dimension)

            if value is None:
                reasons.append(f"Missing {dimension} value.")
            elif not _is_valid_number(value):
                reasons.append(
                    f"Invalid {dimension} value. "
                    "It must be greater than zero."
                )

        volume = measurement.get("calculated_volume")
        if volume is not None and not _is_valid_number(volume):
            reasons.append(
                "Invalid calculated volume. It must be greater than zero."
            )

        results.append({
            **measurement,
            "anomaly_reasons": reasons,
            "anomaly_method": "Basic validation",
            "anomaly_score": None,
        })

    return results


def detect_statistical_outliers(measurements, minimum_records=8):
    """Use the IQR method when there are not enough records for ML."""
    if len(measurements) < minimum_records:
        for measurement in measurements:
            if not measurement["anomaly_reasons"]:
                measurement["anomaly_method"] = (
                    "Basic validation only "
                    f"(fewer than {minimum_records} records)"
                )
        return measurements

    for dimension in ["length", "width", "height", "calculated_volume"]:
        values = [
            m.get(dimension)
            for m in measurements
            if _is_valid_number(m.get(dimension))
        ]

        if len(values) < minimum_records:
            continue

        quartiles = statistics.quantiles(
            sorted(values), n=4, method="inclusive"
        )
        q1, q3 = quartiles[0], quartiles[2]
        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_limit = q1 - 1.5 * iqr
        upper_limit = q3 + 1.5 * iqr

        for measurement in measurements:
            value = measurement.get(dimension)

            if (
                _is_valid_number(value)
                and (value < lower_limit or value > upper_limit)
            ):
                reason = (
                    f"Unusual {dimension.replace('_', ' ')}: {value:g}. "
                    "It is outside this project's usual statistical range."
                )
                if reason not in measurement["anomaly_reasons"]:
                    measurement["anomaly_reasons"].append(reason)

    for measurement in measurements:
        if measurement["anomaly_method"] == "Basic validation":
            measurement["anomaly_method"] = "Statistical check (IQR)"

    return measurements


def _measurement_features(measurement):
    """Numbers given to Isolation Forest for one measurement."""
    length = measurement.get("length")
    width = measurement.get("width")
    height = measurement.get("height")
    volume = measurement.get("calculated_volume")
    items = measurement.get("items") or 1
    reported = measurement.get("reported_volume")

    if not all(_is_valid_number(v) for v in [length, width, height, volume]):
        return None

    if not _is_valid_number(items):
        items = 1

    # 1.0 means the reported volume matches the calculated volume.
    reported_ratio = reported / volume if _is_valid_number(reported) else 1.0

    return [length, width, height, items, volume, reported_ratio]


def detect_ml_outliers(measurements):
    """
    Use Scikit-learn Isolation Forest when a project has enough records.

    Returns True when the ML model was used. A fixed random_state keeps
    the result the same each time the same data is checked.
    """
    feature_rows = []
    valid_measurements = []

    for measurement in measurements:
        features = _measurement_features(measurement)
        if features is not None:
            feature_rows.append(features)
            valid_measurements.append(measurement)

    if len(valid_measurements) < MINIMUM_ML_RECORDS:
        return False

    # If every row is identical, there is no pattern for ML to learn.
    if len({tuple(row) for row in feature_rows}) < 3:
        return False

    try:
        from sklearn.ensemble import IsolationForest
    except ImportError:
        return False

    model = IsolationForest(
        n_estimators=100,
        contamination="auto",
        random_state=42,
    )
    predictions = model.fit_predict(feature_rows)
    scores = model.decision_function(feature_rows)

    for measurement, prediction, score in zip(
        valid_measurements, predictions, scores
    ):
        measurement["anomaly_method"] = (
            "Machine learning (Isolation Forest)"
        )
        measurement["anomaly_score"] = round(float(score), 4)

        if prediction == -1:
            reason = (
                "Isolation Forest marked this measurement as unusual "
                "compared with the project's other measurements."
            )
            if reason not in measurement["anomaly_reasons"]:
                measurement["anomaly_reasons"].append(reason)

    return True


def classify_risk(anomaly_reasons):
    if not anomaly_reasons:
        return "NORMAL"

    if any(
        "Invalid" in reason or "Missing" in reason
        for reason in anomaly_reasons
    ):
        return "HIGH"

    return "REVIEW"


def analyze_measurements(measurements):
    """
    Main anomaly detection function used by the pages.

    Invalid values are always checked first. Then SiteSure uses
    Isolation Forest for larger projects and IQR statistics for
    smaller projects. Each result says which method was used.
    """
    results = detect_dimension_anomalies(measurements)

    used_ml = detect_ml_outliers(results)
    if not used_ml:
        results = detect_statistical_outliers(results)

    for measurement in results:
        measurement["risk_level"] = classify_risk(
            measurement["anomaly_reasons"]
        )
        measurement["review_required"] = (
            measurement["risk_level"] != "NORMAL"
        )

    return results
