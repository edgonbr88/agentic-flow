# Adaptador Selenium

Lenguajes: Python (`selenium` + `pytest`), Java (`selenium-java` + JUnit 5), JavaScript
(`selenium-webdriver` + Mocha). Selenium Manager descarga el driver automáticamente.

## Python (recomendado para standalone)

```
e2e/
  requirements.txt        # selenium, pytest
  conftest.py             # fixture driver + base_url
  test_<key>.py
```

```python
# conftest.py
import os, pytest
from selenium import webdriver

@pytest.fixture
def base_url():
    return os.environ["E2E_BASE_URL"]

@pytest.fixture
def driver():
    d = webdriver.Chrome()
    d.implicitly_wait(5)
    yield d
    d.quit()
```

```python
# test_<key>.py
from selenium.webdriver.common.by import By

def test_TC_H01_descripcion(driver, base_url):
    driver.get(f"{base_url}/<ruta>")
    # pasos del caso
    assert driver.find_element(By.CSS_SELECTOR, "[data-testid='<id>']").is_displayed()
    driver.save_screenshot("results/TC-H01.png")
```

## Java (JUnit 5)

Clase `<Key>E2ETest` con métodos `@Test @DisplayName("TC-H01 — <descripción>")`, driver en
`@BeforeEach`/`@AfterEach`, URL desde `System.getenv("E2E_BASE_URL")`, capturas con
`((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE)`.

## Login

- **login manual**: abrir el navegador (sin headless) en `/login` y esperar a que el
  usuario termine: `input("Inicia sesión en el navegador y presiona Enter…")` (Python) o
  `WebDriverWait(driver, 300).until(EC.url_contains("/<ruta-post-login>"))`. Para no repetir
  el login, ejecutar los casos en una misma sesión (fixture con `scope="session"`).
- **env-credentials**: completar el formulario con `os.environ["E2E_USER"]` y
  `os.environ["E2E_PASSWORD"]`.
- **storage-state**: no hay equivalente directo; reutilizar el perfil del navegador
  (`--user-data-dir=<carpeta>` en las opciones de Chrome) tras un login manual inicial.

## Ejecución (la hace el usuario)

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
mkdir -p results
pytest --junitxml=results/junit.xml            # todos
pytest -k TC_H01 --junitxml=results/junit.xml  # uno
```

Java: `mvn test` (JUnit genera `target/surefire-reports/*.xml`). Reporte: **JUnit** XML.
