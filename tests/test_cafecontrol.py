from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from tests.helpers import login, open_new_product, fill_product, save_product, product_rows
from selenium.webdriver.support.ui import Select

# HU-01: Inicio de sesión

def test_hu01_camino_feliz_login_correcto(driver, wait):
    login(driver, wait)
    wait.until(EC.visibility_of_element_located((By.ID, "appView")))
    assert "hidden" not in driver.find_element(By.ID, "appView").get_attribute("class")
    assert "Administración de productos" in driver.page_source

def test_hu01_negativa_contrasena_incorrecta(driver, wait):
    login(driver, wait, password="Incorrecta123")
    error = wait.until(EC.visibility_of_element_located((By.ID, "loginError")))
    assert "Correo o contraseña incorrectos" in error.text
    assert "hidden" in driver.find_element(By.ID, "appView").get_attribute("class")

def test_hu01_limites_campos_vacios(driver, wait):
    driver.find_element(By.CSS_SELECTOR, '[data-testid="login-submit"]').click()
    error = wait.until(EC.visibility_of_element_located((By.ID, "loginError")))
    assert "Completa el correo electrónico y la contraseña" in error.text

# HU-02: Registrar productos

def test_hu02_camino_feliz_registrar_producto(driver, wait):
    login(driver, wait)
    open_new_product(driver, wait)
    fill_product(driver, "Latte de prueba", "Café con leche", "Bebidas", "180", "20", "Disponible")
    save_product(driver)
    wait.until(lambda d: any("Latte de prueba" in row.text for row in product_rows(d)))
    assert any("Latte de prueba" in row.text for row in product_rows(driver))

def test_hu02_negativa_nombre_invalido(driver, wait):
    login(driver, wait)
    open_new_product(driver, wait)
    fill_product(driver, "AB")
    save_product(driver)
    error = wait.until(EC.visibility_of_element_located((By.ID, "productError")))
    assert "entre 3 y 60 caracteres" in error.text
    assert "hidden" not in driver.find_element(By.ID, "productModal").get_attribute("class")

def test_hu02_limites_valores_minimos(driver, wait):
    login(driver, wait)
    open_new_product(driver, wait)
    fill_product(driver, "ABC", "D" * 200, "Bebidas", "1", "0", "Disponible")
    save_product(driver)
    wait.until(lambda d: any("ABC" in row.text for row in product_rows(d)))
    assert any("ABC" in row.text for row in product_rows(driver))

# HU-03: Consultar, buscar y filtrar

def test_hu03_camino_feliz_buscar_y_filtrar(driver, wait):
    login(driver, wait)
    search = driver.find_element(By.CSS_SELECTOR, '[data-testid="product-search"]')
    search.send_keys("Capuchino")
    wait.until(lambda d: len(product_rows(d)) == 1)
    assert "Capuchino" in product_rows(driver)[0].text
    driver.find_element(By.CSS_SELECTOR, '[data-testid="category-filter"]').send_keys("Bebidas")
    assert len(product_rows(driver)) == 1

def test_hu03_negativa_busqueda_sin_coincidencias(driver, wait):
    login(driver, wait)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="product-search"]').send_keys("Producto inexistente 123")
    wait.until(EC.visibility_of_element_located((By.ID, "emptyState")))
    assert "No hay productos para mostrar" in driver.find_element(By.ID, "emptyState").text
    assert len(product_rows(driver)) == 0

# def test_hu03_limites_limpiar_busqueda_y_filtros(driver, wait):
#    login(driver, wait)
#    search = driver.find_element(By.CSS_SELECTOR, '[data-testid="product-search"]')
#    search.send_keys("Capuchino")
#    wait.until(lambda d: len(product_rows(d)) == 1)
#    search.clear()
#    driver.find_element(By.ID, "categoryFilter").send_keys("Todas")
#    driver.find_element(By.ID, "availabilityFilter").send_keys("Todos")
#    wait.until(lambda d: len(product_rows(d)) == 4)
#    assert len(product_rows(driver)) == 4

def test_hu03_limites_limpiar_busqueda_y_filtros(driver, wait):
    login(driver, wait)

    search = driver.find_element(By.CSS_SELECTOR, '[data-testid="product-search"]')

    # Buscar un producto específico.
    search.send_keys("Capuchino")
    wait.until(lambda d: len(product_rows(d)) == 1)

    assert "Capuchino" in product_rows(driver)[0].text

    # Limpiar la búsqueda y actualizar la vista.
    driver.execute_script("""
        arguments[0].value = '';
        arguments[0].dispatchEvent(
            new Event('input', { bubbles: true })
        );
    """, search)

    # Restablecer ambos filtros.
    Select(driver.find_element(By.ID, "categoryFilter")).select_by_value("Todas")
    Select(driver.find_element(By.ID, "availabilityFilter")).select_by_value("Todos")

    # Comprobar que aparecen los cuatro productos iniciales.
    wait.until(lambda d: len(product_rows(d)) == 4)

    assert len(product_rows(driver)) == 4
    assert driver.find_element(By.ID, "searchInput").get_attribute("value") == ""
    
# HU-04: Editar productos

def test_hu04_camino_feliz_actualizar_producto(driver, wait):
    login(driver, wait)
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="edit-product-1"]'))).click()
    wait.until(EC.visibility_of_element_located((By.ID, "productModal")))
    driver.find_element(By.ID, "productPrice").clear()
    driver.find_element(By.ID, "productPrice").send_keys("150")
    driver.find_element(By.ID, "productStock").clear()
    driver.find_element(By.ID, "productStock").send_keys("30")
    save_product(driver)
    wait.until(EC.text_to_be_present_in_element((By.CSS_SELECTOR, '[data-testid="product-row-1"]'), "150.00"))
    assert "30" in driver.find_element(By.CSS_SELECTOR, '[data-testid="product-row-1"]').text

def test_hu04_negativa_actualizar_con_nombre_invalido(driver, wait):
    login(driver, wait)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="edit-product-1"]').click()
    wait.until(EC.visibility_of_element_located((By.ID, "productModal")))
    name = driver.find_element(By.ID, "productName")
    name.clear()
    name.send_keys("AB")
    save_product(driver)
    error = wait.until(EC.visibility_of_element_located((By.ID, "productError")))
    assert "entre 3 y 60 caracteres" in error.text
    assert "Café americano" in driver.find_element(By.CSS_SELECTOR, '[data-testid="product-row-1"]').text

def test_hu04_limites_actualizar_con_valores_maximos(driver, wait):
    login(driver, wait)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="edit-product-1"]').click()
    wait.until(EC.visibility_of_element_located((By.ID, "productModal")))
    fill_product(driver, "N" * 60, "D" * 200, "Postres", "10000", "500", "Disponible")
    save_product(driver)
    wait.until(lambda d: "10,000.00" in d.find_element(By.CSS_SELECTOR, '[data-testid="product-row-1"]').text or "10000.00" in d.find_element(By.CSS_SELECTOR, '[data-testid="product-row-1"]').text)
    row = driver.find_element(By.CSS_SELECTOR, '[data-testid="product-row-1"]')
    assert "500" in row.text
    assert "Postres" in row.text

# HU-05: Eliminar productos

def test_hu05_camino_feliz_eliminar_confirmando(driver, wait):
    login(driver, wait)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="delete-product-1"]').click()
    wait.until(EC.alert_is_present()).accept()
    wait.until(lambda d: len(product_rows(d)) == 3)
    assert all("Café americano" not in row.text for row in product_rows(driver))

def test_hu05_negativa_cancelar_eliminacion(driver, wait):
    login(driver, wait)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="delete-product-1"]').click()
    wait.until(EC.alert_is_present()).dismiss()
    assert len(product_rows(driver)) == 4
    assert "Café americano" in driver.find_element(By.CSS_SELECTOR, '[data-testid="product-row-1"]').text

def test_hu05_limites_eliminar_ultimo_producto(driver, wait):
    login(driver, wait)
    # Eliminar los cuatro productos iniciales, confirmando cada diálogo.
    for product_id in [1, 2, 3, 4]:
        driver.find_element(By.CSS_SELECTOR, f'[data-testid="delete-product-{product_id}"]').click()
        wait.until(EC.alert_is_present()).accept()
        wait.until(lambda d: len(product_rows(d)) == 4 - [1, 2, 3, 4].index(product_id) - 1)
    wait.until(EC.visibility_of_element_located((By.ID, "emptyState")))
    assert len(product_rows(driver)) == 0
    assert driver.find_element(By.ID, "totalCount").text == "0"
    assert "No hay productos para mostrar" in driver.find_element(By.ID, "emptyState").text
