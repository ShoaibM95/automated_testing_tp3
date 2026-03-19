from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class FormPage:
    def __init__(self, selenium, live_server, form):
        self.selenium = selenium
        self.selenium.get(f"{live_server.url}/forms/{form.slug}/")

    def get_input(self, label):
        return self.selenium.find_element(
            By.XPATH,
            f"//label[contains(normalize-space(.), '{label}')]/following-sibling::*[1]"
        )

    def write_in_input(self, label, value):
        field = self.get_input(label)
        field.clear()
        field.send_keys(value)
        field.send_keys(Keys.TAB)

    def assert_has_error(self, message):
        error = self.selenium.find_element(By.CSS_SELECTOR, ".error-message")
        WebDriverWait(self.selenium, 3).until(EC.visibility_of(error))
        assert error.is_displayed()
        assert error.text == message

    def assert_no_error(self):
        error = self.selenium.find_element(By.CSS_SELECTOR, ".error-message")
        WebDriverWait(self.selenium, 3).until(EC.invisibility_of_element(error))
        assert not error.is_displayed()

    def submit_access_email(self, email):
        field = self.selenium.find_element(By.ID, "id_access_email")
        field.clear()
        field.send_keys(email)
        self.selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()