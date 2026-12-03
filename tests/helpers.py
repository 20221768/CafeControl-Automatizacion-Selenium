from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

EMAIL = "admin@cafecontrol.test"
PASSWORD = "CafeControl123"

def login(driver, wait, email=EMAIL, password=PASSWORD):
    wait.until(EC.visibility_of_element_located((By.ID, "email"))).send_keys(email)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="login-submit"]').click()

def open_new_product(driver, wait):
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="open-create"]'))).click()
    wait.until(EC.visibility_of_element_located((By.ID, "productModal")))

def fill_product(driver, name, description="Producto de prueba", category="Bebidas", price="150", stock="10", availability="Disponible"):
    driver.find_element(By.ID, "productName").clear()
    driver.find_element(By.ID, "productName").send_keys(name)
    driver.find_element(By.ID, "productDescription").clear()
    driver.find_element(By.ID, "productDescription").send_keys(description)
    driver.find_element(By.ID, "productCategory").send_keys(category)
    driver.find_element(By.ID, "productPrice").clear()
    driver.find_element(By.ID, "productPrice").send_keys(str(price))
    driver.find_element(By.ID, "productStock").clear()
    driver.find_element(By.ID, "productStock").send_keys(str(stock))
    driver.find_element(By.ID, "productAvailability").send_keys(availability)

def save_product(driver):
    driver.find_element(By.CSS_SELECTOR, '[data-testid="save-product"]').click()

def product_rows(driver):
    return driver.find_elements(By.CSS_SELECTOR, '#productsTableBody tr[data-testid^="product-row-"]')
