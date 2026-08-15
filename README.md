DCA Tracker 📈DCA Tracker es una aplicación de escritorio ligera y moderna desarrollada con Python y PyQt6, diseñada para planificar, registrar y monitorizar estrategias de inversión basadas en Dollar Cost Averaging (DCA).🚀 Características principalesAsistente de configuración paso a paso: Configura la cantidad total a invertir, la duración en meses y la distribución por activo.Cálculo dinámico bidireccional: Ajusta el porcentaje asignado a cada producto o su importe en euros; los valores se recalcularán automáticamente.Gestión por tarjetas mensuales: Visualiza de un vistazo el estado de cada mes (Pendiente vs. Completado) y accede al detalle de cada aportación con un clic.Persistencia aislada (Estándar nativo): La base de datos (dca_data.json) y los recursos gráficos se guardan automáticamente en los directorios reservados del sistema operativo para evitar directorios desordenados o pérdidas de datos al mover el ejecutable.Personalización visual (Temas): Incluye 5 paletas de color con interfaz estilizada (Navy Azul, Gris Pizarra, Ciruela, Bosque y Modo Claro).Diálogo de incidencias: Registra aclaraciones o imprevistos de mercado tanto a nivel mensual como de forma global.Exportación de datos: Exporta el historial completo de tu plan a formato CSV con un solo clic.🛠️ Requisitos e InstalaciónRequisitos previosPython 3.10 o superior.1. Clonar el repositorioBashgit clone https://github.com/tu-usuario/dca-tracker.git
cd dca-tracker
2. Crear y activar un entorno virtual (Opcional pero recomendado)Bash# En Linux / macOS
python3 -m venv venv
source venv/bin/activate

# En Windows
python -m venv venv
venv\Scripts\activate
3. Instalar dependenciasBashpip install PyQt6
4. Ejecutar la aplicaciónBashpython main.py
📂 Dónde se guardan tus datosPara mantener limpia la carpeta del programa y proteger tus datos de borrados accidentales, la app detecta automáticamente tu sistema operativo y utiliza las rutas estándar del sistema:Sistema OperativoRuta del directorio de datosLinux / BSD~/.local/share/dca_tracker/WindowsC:\Users\<Usuario>\AppData\Roaming\DCATracker\macOS~/Library/Application Support/DCATracker/📦 Compilar a ejecutable binarioSi deseas empaquetar la aplicación en un archivo ejecutable único (.exe en Windows o binario autónomo en Linux/macOS), puedes usar PyInstaller:Bashpip install pyinstaller
pyinstaller --onefile --noconsole main.py
El ejecutable generado se encontrará en la carpeta dist/. Al usar la persistencia nativa del sistema, el ejecutable puede moverse a cualquier ubicación (Escritorio, USB, etc.) sin perder la base de datos ni los gráficos.📄 LicenciaEste proyecto se distribuye bajo la licencia MIT. Puedes usarlo, modificarlo y distribuirlo libremente.
