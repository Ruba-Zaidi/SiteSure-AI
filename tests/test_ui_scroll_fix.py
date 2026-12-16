"""Simple checks for the input-field scroll fix in src/ui.py."""

import unittest

from src.ui import build_scroll_fix_script


class InputScrollFixTests(unittest.TestCase):
    def test_script_listens_before_inputs_can_trap_wheel(self):
        script = build_scroll_fix_script()

        self.assertIn('doc.addEventListener(', script)
        self.assertIn('sitesureWheelHandler', script)
        self.assertIn('composedPath', script)
        self.assertIn("capture: true", script)
        self.assertIn("passive: false", script)
        self.assertIn("event.preventDefault()", script)
        self.assertIn("container.scrollBy", script)

    def test_script_covers_common_form_controls(self):
        script = build_scroll_fix_script()

        for selector in [
            '[data-testid="stNumberInput"]',
            '[data-testid="stTextInput"]',
            '[data-testid="stTextArea"]',
            '[data-testid="stSelectbox"]',
            '[data-testid="stDateInput"]',
            '[data-testid="stTimeInput"]',
            '[data-testid="stSlider"]',
            '[data-testid="stRadio"]',
            '[data-testid="stCheckbox"]',
        ]:
            self.assertIn(selector, script)

    def test_script_keeps_open_dropdowns_and_textareas_usable(self):
        script = build_scroll_fix_script()

        self.assertIn('[role="listbox"]', script)
        self.assertIn("openMenuIsShowing()", script)
        self.assertIn("doc.activeElement === textarea", script)
        self.assertIn("__sitesureWheelHandler", script)
        self.assertIn("removeEventListener", script)
        self.assertIn("event.deltaMode", script)


if __name__ == "__main__":
    unittest.main()
