# MathVision
## Documento de propósito y plan de desarrollo

**Nombre del proyecto:** MathVision  
**Tipo de proyecto:** Aplicación de reconocimiento y resolución de operaciones matemáticas a partir de imágenes  
**Lenguaje principal:** Python

---

## 1. Propósito del proyecto

MathVision tiene como propósito desarrollar una aplicación que reciba una imagen con una operación matemática, identifique los números y símbolos que aparecen en ella mediante reconocimiento óptico de caracteres (OCR), interprete la expresión reconocida y calcule su resultado.

La aplicación busca demostrar cómo pueden combinarse técnicas de visión por computadora y herramientas de procesamiento simbólico para automatizar una tarea matemática sencilla.

En su primera versión, MathVision estará enfocado en fotografías claras de operaciones aritméticas. No pretende sustituir la enseñanza de las matemáticas ni garantizar el reconocimiento de cualquier escritura; será un prototipo académico cuyo funcionamiento y limitaciones se evaluarán mediante pruebas.

## 2. Planteamiento del problema

Para resolver una operación matemática a partir de una fotografía, normalmente una persona debe transcribir manualmente los números y símbolos a una calculadora o a un programa. Este paso puede resultar repetitivo y provocar errores de captura.

MathVision propone automatizar parte de ese proceso: obtener una imagen, reconocer la expresión matemática y resolverla. El reto principal consiste en que una imagen no contiene directamente una expresión que Python pueda calcular. Primero debe procesarse y reconocerse, y después debe verificarse que el texto obtenido represente una operación válida.

## 3. Objetivos

### Objetivo general

Desarrollar un prototipo funcional que identifique operaciones matemáticas en imágenes y calcule sus resultados mediante herramientas de reconocimiento óptico de caracteres y procesamiento simbólico.

### Objetivos específicos

- Recibir y preparar imágenes para facilitar el reconocimiento de caracteres.
- Extraer números y símbolos matemáticos de la imagen mediante OCR.
- Validar e interpretar la expresión reconocida antes de resolverla.
- Calcular el resultado utilizando la biblioteca SymPy.
- Presentar al usuario la expresión detectada y el resultado.
- Evaluar el desempeño del prototipo con un conjunto de imágenes de prueba.

## 4. Alcance de la primera versión

Para mantener el proyecto realizable dentro del tiempo disponible, la primera versión reconocerá principalmente:

- Sumas.
- Restas.
- Multiplicaciones.
- Divisiones.
- Paréntesis y jerarquía de operaciones.
- Potencias.
- Raíces cuadradas, cuando el OCR permita representarlas de forma compatible.

Se priorizarán imágenes nítidas, con buena iluminación, contraste suficiente y una sola operación claramente visible.

### Funciones que quedan fuera de la primera versión

- Resolver ecuaciones con incógnitas.
- Interpretar problemas matemáticos escritos en lenguaje natural.
- Reconocer diagramas o expresiones matemáticas extensas.
- Garantizar el reconocimiento de escritura manuscrita difícil o símbolos encimados.

El reconocimiento de operaciones manuscritas podrá considerarse una ampliación si el tiempo y los resultados de la primera versión lo permiten.

## 5. Tecnologías propuestas

| Tecnología | Responsabilidad |
|---|---|
| Python | Lenguaje principal del proyecto. |
| OpenCV | Carga, limpieza y preprocesamiento de imágenes. |
| EasyOCR | Reconocimiento de texto y caracteres presentes en la imagen. |
| SymPy | Interpretación y resolución simbólica de expresiones matemáticas. |
| Streamlit | Construcción de la interfaz web del prototipo. |

Se procurará utilizar herramientas gratuitas y ejecutar la aplicación localmente, sin depender de servicios externos de pago.

## 6. Arquitectura y organización del código

El desarrollo se dividirá en cuatro módulos principales para separar responsabilidades y facilitar las pruebas.

### 6.1. `image_processor.py` — Procesamiento de imágenes

**Propósito:** preparar la imagen antes de enviarla al sistema OCR.

Responsabilidades:

- Recibir la imagen cargada por el usuario.
- Comprobar que el archivo pueda abrirse y procesarse.
- Convertir la imagen a escala de grises cuando sea conveniente.
- Ajustar contraste y aplicar técnicas básicas de reducción de ruido.
- Preparar una imagen procesada para el reconocimiento.
- Conservar la imagen original para poder comparar el resultado.

**Resultado esperado:** una imagen preparada para facilitar la detección de números y símbolos.

### 6.2. `ocr_engine.py` — Reconocimiento de caracteres matemáticos

**Propósito:** detectar el contenido textual de la imagen mediante OCR.

Responsabilidades:

- Recibir la imagen procesada.
- Ejecutar EasyOCR para detectar los caracteres.
- Recuperar el texto reconocido y, cuando esté disponible, la información de confianza del reconocimiento.
- Normalizar caracteres frecuentes, por ejemplo, espacios innecesarios o variantes de los signos de multiplicación.
- Entregar la expresión detectada al módulo de resolución.

**Resultado esperado:** una cadena de texto que represente la operación matemática identificada.

El OCR puede confundir caracteres visualmente parecidos, por lo que su resultado no se considerará correcto automáticamente.

### 6.3. `math_solver.py` — Interpretación y resolución matemática

**Propósito:** validar la expresión reconocida y calcular su resultado.

Responsabilidades:

- Recibir la expresión obtenida por el OCR.
- Normalizar los símbolos admitidos.
- Comprobar que la expresión contenga únicamente operaciones y elementos permitidos por el alcance del proyecto.
- Interpretar la expresión mediante las herramientas de análisis de SymPy.
- Calcular el resultado.
- Detectar y comunicar errores, como una división entre cero o una expresión incompleta.

**Consideraciones de seguridad y validación:**

- No se utilizará `eval()` ni se ejecutará directamente el texto producido por el OCR.
- La expresión se analizará mediante un procedimiento controlado y una lista permitida de operadores, símbolos y funciones.
- Se rechazará cualquier contenido que no corresponda a una expresión matemática admitida.
- La aplicación solicitará confirmación o corrección del usuario cuando el reconocimiento sea dudoso.

**Resultado esperado:** el resultado matemático o un mensaje que explique por qué no fue posible resolver la expresión.

### 6.4. `app.py` — Interfaz de usuario

**Propósito:** permitir que una persona utilice el sistema sin interactuar directamente con el código.

Responsabilidades:

- Mostrar el nombre y una breve descripción de MathVision.
- Permitir cargar una imagen.
- Mostrar la imagen original y, si resulta útil, la imagen procesada.
- Presentar la expresión reconocida por el OCR.
- Permitir que el usuario corrija o confirme la expresión antes de resolverla.
- Mostrar el resultado o los mensajes de error correspondientes.

La interfaz se desarrollará con Streamlit para reducir el tiempo necesario para construir el prototipo.

## 7. Flujo general de funcionamiento

El proceso completo será el siguiente:

1. **Entrada:** el usuario carga una fotografía que contiene una operación matemática.
2. **Preprocesamiento:** `image_processor.py` prepara la imagen para mejorar las condiciones de reconocimiento.
3. **Reconocimiento:** `ocr_engine.py` utiliza EasyOCR para extraer los números y símbolos.
4. **Revisión:** la aplicación muestra la expresión detectada y permite que el usuario la corrija o confirme.
5. **Validación y resolución:** `math_solver.py` comprueba que la expresión sea válida y la resuelve mediante SymPy.
6. **Salida:** `app.py` presenta la operación interpretada y su resultado.

La revisión del usuario es importante porque un error de reconocimiento puede cambiar completamente el significado de una operación.

## 8. Plan de desarrollo

### Fase 1. Preparación del entorno

- Crear el repositorio y la estructura inicial del proyecto.
- Instalar Python y las bibliotecas necesarias.
- Verificar que OpenCV, EasyOCR, SymPy y Streamlit funcionen en el entorno seleccionado.

### Fase 2. Procesamiento de imágenes

- Implementar la carga de imágenes.
- Incorporar conversión a escala de grises, ajustes de contraste y reducción básica de ruido.
- Probar el procesamiento con fotografías de distinta iluminación y calidad.

### Fase 3. Integración del OCR

- Configurar EasyOCR.
- Extraer texto de imágenes de operaciones matemáticas.
- Revisar los errores de reconocimiento más frecuentes.
- Normalizar los símbolos que se utilizarán en la primera versión.

### Fase 4. Interpretación matemática

- Definir las operaciones y funciones permitidas.
- Implementar la validación de expresiones.
- Integrar SymPy para resolver las operaciones admitidas.
- Manejar expresiones incompletas, caracteres no permitidos y errores matemáticos.

### Fase 5. Interfaz e integración

- Construir la interfaz con Streamlit.
- Conectar los cuatro módulos.
- Mostrar la expresión detectada y permitir su corrección.
- Presentar resultados y mensajes de error de manera clara.

### Fase 6. Pruebas y documentación

- Ejecutar el conjunto de pruebas.
- Registrar los aciertos y errores del reconocimiento.
- Corregir fallos encontrados.
- Preparar capturas de pantalla y resultados para el reporte y la exposición.

## 9. Plan de pruebas y evaluación

Se preparará un conjunto inicial de aproximadamente 30 a 50 imágenes. Las imágenes incluirán operaciones básicas, paréntesis, potencias y raíces, con variaciones moderadas de iluminación, tamaño y orientación.

Se evaluarán por separado dos aspectos:

### Reconocimiento de la operación

- ¿El OCR identificó correctamente los números?
- ¿Reconoció los operadores y paréntesis?
- ¿La expresión completa coincide con la operación de la imagen?

Se registrará la cantidad de expresiones reconocidas correctamente respecto del total de imágenes probadas.

### Resolución de la operación

- ¿La expresión válida produjo el resultado esperado?
- ¿Se detectaron correctamente expresiones inválidas?
- ¿Se manejaron adecuadamente casos especiales, como la división entre cero?

Se comparará el resultado de la aplicación con una solución de referencia calculada previamente.

Los resultados se presentarán mediante una tabla y, si es posible, gráficas sencillas. Se distinguirán los errores de OCR de los errores de interpretación o cálculo, ya que corresponden a etapas diferentes.

## 10. Limitaciones y consideraciones

- La calidad de la fotografía influye directamente en el reconocimiento.
- EasyOCR es una herramienta de OCR general y puede no interpretar correctamente toda la notación matemática.
- Los símbolos como raíces, fracciones y exponentes pueden requerir un tratamiento especial.
- Una expresión reconocida incorrectamente puede producir un resultado matemático válido, pero que no corresponda a la imagen original.
- La confirmación del usuario ayuda a reducir este problema, pero no elimina todas las limitaciones.
- El prototipo tendrá un alcance acotado y sus resultados se reportarán de acuerdo con las pruebas realizadas, sin afirmar una precisión que no haya sido medida.

## 11. Entregables esperados

Al finalizar el proyecto se espera contar con:

1. Código fuente organizado en los cuatro módulos propuestos.
2. Aplicación funcional ejecutable localmente mediante Streamlit.
3. Conjunto de imágenes utilizado para las pruebas, respetando las condiciones de uso de sus fuentes.
4. Registro de resultados y evaluación del reconocimiento.
5. Capturas de pantalla que demuestren el funcionamiento.
6. Reporte técnico con planteamiento del problema, metodología, arquitectura, resultados, limitaciones y referencias bibliográficas.
7. Presentación para explicar el proyecto y realizar una demostración en vivo.

## 12. Resultado esperado

MathVision será un prototipo académico capaz de recibir una fotografía clara de una operación matemática, reconocer su contenido, permitir que el usuario revise la expresión detectada y mostrar su solución.

El valor del proyecto estará en demostrar la integración de visión por computadora, reconocimiento óptico de caracteres y procesamiento simbólico en una aplicación funcional, así como en evaluar de manera transparente sus aciertos y limitaciones.
