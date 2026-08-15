# DCA Tracker 📈

> **DCA Tracker** es una aplicación de escritorio ligera y moderna desarrollada en **Python** y **PyQt6**, diseñada para planificar, registrar y monitorizar estrategias de inversión basadas en *Dollar Cost Averaging* (DCA).

---

## ✨ Funcionalidades Principales

* **Asistente de configuración guiado:** Define el capital total a invertir, la duración del plan en meses y la distribución entre tus activos.
* **Cálculo dinámico bidireccional:** Ajusta el porcentaje o el importe en euros de cada producto; los valores se recalculan en tiempo real.
* **Panel de control por tarjetas:** Visualización clara de los meses pendientes y completados con barra de progreso del capital invertido.
* **Persistencia aislada nativa:** Guarda la base de datos (`dca_data.json`) en directorios de usuario del sistema operativo para evitar pérdida de datos si se mueve el ejecutable.
* **Personalización visual:** Incluye 5 temas de interfaz (*Navy Azul, Gris Pizarra, Ciruela, Bosque y Modo Claro*).
* **Gestión de incidencias:** Módulo para añadir notas e imprevistos tanto por mes como a nivel global.
* **Exportación CSV:** Exportación limpia de todo el registro de aportaciones a hojas de cálculo.

---

## 🛠️ Requisitos e Instalación

### Requisitos
* **Python 3.10** o superior.

### Pasos de instalación

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/tu-usuario/dca-tracker.git](https://github.com/tu-usuario/dca-tracker.git)
   cd dca-tracker
   ```

2. **Crear y activar entorno virtual:**
   ```bash
   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install PyQt6
   ```

4. **Iniciar la aplicación:**
   ```bash
   python main.py
   ```

---

## 💾 Ubicación de la Base de Datos

La aplicación detecta el sistema operativo y guarda la información en la ruta nativa correspondiente:

| Sistema Operativo | Ruta de Almacenamiento |
| :--- | :--- |
| **Linux / BSD** | `~/.local/share/dca_tracker/` |
| **Windows** | `%APPDATA%\DCATracker\` |
| **macOS** | `~/Library/Application Support/DCATracker/` |

---

## 📦 Compilar a Ejecutable Nivel Producción

Para empaquetar la aplicación en un archivo ejecutable único (`.exe` o binario ejecutable) mediante **PyInstaller**:

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole main.py
```

El ejecutable generado se guardará en la carpeta `dist/`. Gracias a la persistencia en carpetas del sistema, puedes mover el ejecutable a cualquier ubicación sin perder tus registros.

---

## 📄 Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Consulta el archivo `LICENSE` para más detalles.
