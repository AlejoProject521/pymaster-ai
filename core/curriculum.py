"""Currículo interactivo de Intermedio (puente TecnoBinaria) a Master Python + IA con Gemini."""

from __future__ import annotations

from typing import Any

MODULES: list[dict[str, Any]] = [
    {
        "id": "module_1",
        "order": 1,
        "title": "Funciones & Modularidad Pro",
        "subtitle": "Puente desde Python Intermedio: domina funciones flexibles, tipos y decoradores",
        "icon": "⚡",
        "color": "#6366f1",
    },
    {
        "id": "module_2",
        "order": 2,
        "title": "POO & Arquitectura Limpia",
        "subtitle": "De clases básicas a diseño profesional con propiedades, dataclasses y manejo de errores",
        "icon": "🏛️",
        "color": "#8b5cf6",
    },
    {
        "id": "module_3",
        "order": 3,
        "title": "Python Nivel Master",
        "subtitle": "Generadores, SQLite seguro, procesamiento estructurado y patrones Pythonic",
        "icon": "🐍",
        "color": "#10b981",
    },
    {
        "id": "module_4",
        "order": 4,
        "title": "Datos, APIs & Asincronía",
        "subtitle": "Validación de esquemas, resiliencia de red, asyncio y pruebas confiables",
        "icon": "🌐",
        "color": "#f59e0b",
    },
    {
        "id": "module_5",
        "order": 5,
        "title": "Python + IA con Gemini",
        "subtitle": "Tu objetivo primario: Prompts estructurados, Búsqueda Semántica, RAG y Agentes",
        "icon": "🤖",
        "color": "#06b6d4",
    },
]

EXERCISES: list[dict[str, Any]] = [
    # =========================================================================
    # MÓDULO 1: FUNCIONES & MODULARIDAD PRO
    # =========================================================================
    {
        "id": "m1_01_args_kwargs",
        "module_id": "module_1",
        "order": 1,
        "title": "Funciones Flexibles con *args y **kwargs",
        "difficulty": "Intermedio",
        "xp": 60,
        "estimated_minutes": 8,
        "summary": "Crea un constructor dinámico de prompts que acepta reglas variables y metadatos opcionales.",
        "why_ai": "Todas las librerías de IA (Gemini, LangChain, PyTorch) usan *args y **kwargs para recibir configuraciones variables como temperature, max_tokens o reglas dinámicas.",
        "lesson_md": """### De funciones básicas a funciones profesionales
En Python intermedio aprendiste a definir `def saludar(nombre="Mundo"):`. El siguiente salto es aceptar **cantidades variables** de argumentos:

```python
def configurar(modelo: str, *reglas: str, **parametros) -> dict:
    # reglas es una tupla: ("sé breve", "usa español")
    # parametros es un dict: {"temperature": 0.2, "top_p": 0.9}
    return {"modelo": modelo, "reglas": list(reglas), "params": parametros}
```

- `*args` agrupa argumentos posicionales extra en una **tupla**.
- `**kwargs` agrupa argumentos nombrados extra en un **diccionario**.
- Regla de oro: nunca uses listas o diccionarios mutables (`=[]`) como valor por defecto; usa `None`.""",
        "challenge_md": """Implementa la función `construir_prompt(tarea: str, *reglas: str, **opciones) -> dict`:

1. Debe retornar un diccionario con estas 3 claves exactas:
   - `"prompt"`: string que comienza con `"TAREA: " + tarea.strip()`. Si hay reglas en `*reglas`, añade un salto de línea `\\nREGLAS:` seguido de cada regla en una línea con formato `\\n- {regla}`.
   - `"modelo"`: toma el valor de `opciones.get("modelo", "gemini-2.5-flash")`.
   - `"config"`: un diccionario con todas las demás claves de `opciones` **excepto** `"modelo"`.

**Ejemplo:**
```python
construir_prompt("Resume el texto", "Máximo 3 líneas", "En español", modelo="gemini-2.5-pro", temperature=0.3)
# Retorno:
# {
#   "prompt": "TAREA: Resume el texto\\nREGLAS:\\n- Máximo 3 líneas\\n- En español",
#   "modelo": "gemini-2.5-pro",
#   "config": {"temperature": 0.3}
# }
```""",
        "starter_code": '''def construir_prompt(tarea: str, *reglas: str, **opciones) -> dict:
    """Construye un paquete de prompt estructurado para un modelo de IA."""
    # Escribe tu solución aquí
    pass


# Puedes probar tu código con el botón "Ejecutar Código"
if __name__ == "__main__":
    resultado = construir_prompt(
        "Explica qué es un decorador",
        "Usa un ejemplo corto",
        "Tono motivador",
        temperature=0.4,
    )
    print(resultado)
''',
        "solution_code": '''def construir_prompt(tarea: str, *reglas: str, **opciones) -> dict:
    """Construye un paquete de prompt estructurado para un modelo de IA."""
    prompt = f"TAREA: {tarea.strip()}"
    if reglas:
        lineas_reglas = "".join(f"\\n- {r}" for r in reglas)
        prompt += f"\\nREGLAS:{lineas_reglas}"

    modelo = opciones.pop("modelo", "gemini-2.5-flash")
    return {
        "prompt": prompt,
        "modelo": modelo,
        "config": dict(opciones),
    }
''',
        "fallback_hints": [
            "Empieza armando el texto base con `f\"TAREA: {tarea.strip()}\"`. Luego verifica `if reglas:` para concatenar la sección `\\nREGLAS:`.",
            "Para separar `'modelo'` del resto de `opciones`, puedes usar `modelo = opciones.pop('modelo', 'gemini-2.5-flash')` o una dict comprehension `{k: v for k, v in opciones.items() if k != 'modelo'}`.",
            "Recuerda que cada regla debe ir precedida por `\\n- ` justo después de `\\nREGLAS:`."
        ],
        "tests": [
            {
                "name": "Solo tarea sin reglas ni opciones",
                "description": "Debe usar el modelo por defecto y config vacía.",
                "code": """res = construir_prompt("  Traduce esto  ")
assert res["prompt"] == "TAREA: Traduce esto", f"Esperaba 'TAREA: Traduce esto', obtuve {res['prompt']!r}"
assert res["modelo"] == "gemini-2.5-flash", f"Modelo por defecto incorrecto: {res['modelo']!r}"
assert res["config"] == {}, f"Config debería estar vacía, obtuve {res['config']!r}"
"""
            },
            {
                "name": "Con reglas variables (*args)",
                "description": "Debe formatear todas las reglas con viñetas '- '.",
                "code": """res = construir_prompt("Clasifica", "Usa JSON", "Solo 1 palabra")
esperado = "TAREA: Clasifica\\nREGLAS:\\n- Usa JSON\\n- Solo 1 palabra"
assert res["prompt"] == esperado, f"Prompt incorrecto:\\nEsperado: {esperado!r}\\nObtenido: {res['prompt']!r}"
"""
            },
            {
                "name": "Con modelo personalizado y kwargs",
                "description": "Debe extraer 'modelo' y dejar los demás parámetros en 'config'.",
                "code": """res = construir_prompt("Analiza", "Sé preciso", modelo="gemini-2.5-pro", temperature=0.2, max_tokens=500)
assert res["modelo"] == "gemini-2.5-pro"
assert res["config"] == {"temperature": 0.2, "max_tokens": 500}
assert "modelo" not in res["config"]
"""
            },
        ],
    },
    {
        "id": "m1_02_unpacking_typing",
        "module_id": "module_1",
        "order": 2,
        "title": "Type Hints, Retorno Múltiple y Desempaquetado",
        "difficulty": "Intermedio",
        "xp": 65,
        "estimated_minutes": 8,
        "summary": "Analiza estadísticas de tokens de un dataset usando tipado moderno y retorno de tuplas.",
        "why_ai": "Antes de enviar textos a Gemini o entrenar modelos, siempre calculas estadísticas de tokens, máximos, mínimos y costos estimados con tipado estricto.",
        "lesson_md": """### Código legible que se autodocumenta
En Python moderno (3.10+), los **type hints** indican exactamente qué entra y qué sale de una función:

```python
def analizar(valores: list[int]) -> tuple[int, float]:
    total = sum(valores)
    promedio = round(total / len(valores), 2)
    return total, promedio  # Retorno múltiple (tupla)

total, prom = analizar([10, 20, 30])  # Desempaquetado limpio
```

También puedes desempaquetar el primero, los del medio y el último con `*`:
```python
primero, *intermedios, ultimo = [1, 2, 3, 4, 5]
```""",
        "challenge_md": """Implementa `estadisticas_tokens(textos: list[str]) -> tuple[int, float, str]`:

Asume que cada palabra separada por espacios equivale aproximadamente a **1 token** (`len(texto.split())`).
1. Si `textos` está vacía, retorna `(0, 0.0, "")`.
2. Si tiene elementos, retorna una tupla de 3 valores:
   - `total_tokens` (`int`): suma de palabras de todos los textos.
   - `promedio` (`float`): promedio de palabras por texto, redondeado a 2 decimales (`round(..., 2)`).
   - `texto_mas_largo` (`str`): el texto original con mayor cantidad de palabras (en empate, el primero que aparezca).""",
        "starter_code": '''def estadisticas_tokens(textos: list[str]) -> tuple[int, float, str]:
    """Retorna (total_tokens, promedio_redondeado, texto_mas_largo)."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    muestra = ["Hola Gemini", "Python es genial para crear IA", "Código limpio"]
    total, prom, largo = estadisticas_tokens(muestra)
    print(f"Total: {total} | Promedio: {prom} | Más largo: {largo}")
''',
        "solution_code": '''def estadisticas_tokens(textos: list[str]) -> tuple[int, float, str]:
    """Retorna (total_tokens, promedio_redondeado, texto_mas_largo)."""
    if not textos:
        return 0, 0.0, ""
    conteos = [len(t.split()) for t in textos]
    total = sum(conteos)
    promedio = round(total / len(textos), 2)
    mas_largo = max(textos, key=lambda t: len(t.split()))
    return total, promedio, mas_largo
''',
        "fallback_hints": [
            "Primero maneja el caso borde: `if not textos: return 0, 0.0, \"\"`.",
            "Puedes calcular las palabras de cada texto con `[len(t.split()) for t in textos]`.",
            "La función `max(textos, key=lambda t: len(t.split()))` encuentra el texto más largo y en caso de empate conserva el primero."
        ],
        "tests": [
            {
                "name": "Lista vacía",
                "description": "Debe devolver (0, 0.0, '').",
                "code": """assert estadisticas_tokens([]) == (0, 0.0, "")"""
            },
            {
                "name": "Cálculo exacto de total, promedio y texto más largo",
                "description": "Verifica redondeo a 2 decimales y selección correcta.",
                "code": """datos = ["Hola mundo", "Aprender Python con IA es brutal", "Vamos"]
total, prom, largo = estadisticas_tokens(datos)
assert total == 9, f"Total esperado 9, obtuve {total}"
assert prom == 3.0, f"Promedio esperado 3.0, obtuve {prom}"
assert largo == "Aprender Python con IA es brutal"
"""
            },
            {
                "name": "Empate y decimales",
                "description": "En empate debe conservar el primero y redondear a 2 decimales.",
                "code": """datos = ["uno dos", "tres cuatro", "cinco"]
total, prom, largo = estadisticas_tokens(datos)
assert total == 5
assert prom == 1.67, f"Esperaba 1.67, obtuve {prom}"
assert largo == "uno dos"
"""
            },
        ],
    },
    {
        "id": "m1_03_comprehensions_lambda",
        "module_id": "module_1",
        "order": 3,
        "title": "Comprehensions & Lambdas (Estilo Pythonic)",
        "difficulty": "Intermedio",
        "xp": 75,
        "estimated_minutes": 10,
        "summary": "Filtra, transforma y ordena resultados de un modelo de clasificación en pocas líneas limpias.",
        "why_ai": "Cuando un modelo devuelve predicciones con puntajes de confianza, necesitas filtrar umbrales, normalizar etiquetas y ordenar rankings instantáneamente.",
        "lesson_md": """### Transforma datos como un Master
En lugar de escribir bucles `for` largos con `.append()`, Python ofrece **comprehensions** y ordenamiento con `key=lambda`:

```python
# List comprehension con filtro
altos = [x["label"] for x in preds if x["score"] >= 0.8]

# Dict comprehension
indice = {x["label"].lower(): round(x["score"], 2) for x in preds}

# Ordenar de mayor a menor por una clave
top = sorted(preds, key=lambda p: p["score"], reverse=True)
```
Son más rápidas, más expresivas y estándar en cualquier codebase profesional de Python.""",
        "challenge_md": """Implementa `filtrar_predicciones(predicciones: list[dict], umbral: float = 0.7) -> list[dict]`:

Cada elemento de `predicciones` tiene la forma `{"etiqueta": "  Spam ", "confianza": 0.9134}`.
Tu función debe:
1. Conservar solo las predicciones con `confianza >= umbral`.
2. Limpiar cada `"etiqueta"` con `.strip().lower()`.
3. Redondear `"confianza"` a 2 decimales (`round(..., 2)`).
4. Retornar la nueva lista **ordenada de mayor a menor** según `"confianza"` (sin modificar la lista original).""",
        "starter_code": '''def filtrar_predicciones(predicciones: list[dict], umbral: float = 0.7) -> list[dict]:
    """Filtra, normaliza y ordena predicciones de un clasificador IA."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    muestra = [
        {"etiqueta": "  Urgente ", "confianza": 0.854},
        {"etiqueta": "Ruido", "confianza": 0.42},
        {"etiqueta": "VENTAS", "confianza": 0.961},
    ]
    print(filtrar_predicciones(muestra))
''',
        "solution_code": '''def filtrar_predicciones(predicciones: list[dict], umbral: float = 0.7) -> list[dict]:
    """Filtra, normaliza y ordena predicciones de un clasificador IA."""
    filtradas = [
        {
            "etiqueta": p["etiqueta"].strip().lower(),
            "confianza": round(p["confianza"], 2),
        }
        for p in predicciones
        if p["confianza"] >= umbral
    ]
    return sorted(filtradas, key=lambda item: item["confianza"], reverse=True)
''',
        "fallback_hints": [
            "Usa una list comprehension que construya un nuevo diccionario por cada elemento que cumpla `p['confianza'] >= umbral`.",
            "Limpia el texto con `p['etiqueta'].strip().lower()` y redondea con `round(p['confianza'], 2)`.",
            "Finalmente aplica `sorted(filtradas, key=lambda x: x['confianza'], reverse=True)`."
        ],
        "tests": [
            {
                "name": "Filtrado, normalización y orden descendente",
                "description": "Debe excluir menores al umbral, limpiar texto y ordenar.",
                "code": """datos = [
    {"etiqueta": "  Soporte ", "confianza": 0.784},
    {"etiqueta": "SPAM", "confianza": 0.30},
    {"etiqueta": "Ventas", "confianza": 0.956},
]
res = filtrar_predicciones(datos, umbral=0.7)
assert res == [
    {"etiqueta": "ventas", "confianza": 0.96},
    {"etiqueta": "soporte", "confianza": 0.78},
], f"Resultado inesperado: {res}"
"""
            },
            {
                "name": "No muta los datos originales",
                "description": "La lista y diccionarios de entrada deben quedar intactos.",
                "code": """datos = [{"etiqueta": "  IA ", "confianza": 0.888}]
_ = filtrar_predicciones(datos)
assert datos[0]["etiqueta"] == "  IA "
assert datos[0]["confianza"] == 0.888
"""
            },
            {
                "name": "Umbral personalizado inclusivo (>=)",
                "description": "Un valor exactamente igual al umbral debe incluirse.",
                "code": """datos = [{"etiqueta": "OK", "confianza": 0.5}, {"etiqueta": "NO", "confianza": 0.49}]
res = filtrar_predicciones(datos, umbral=0.5)
assert len(res) == 1 and res[0]["etiqueta"] == "ok"
"""
            },
        ],
    },
    {
        "id": "m1_04_decorators",
        "module_id": "module_1",
        "order": 4,
        "title": "Closures y Decoradores Prácticos",
        "difficulty": "Intermedio+",
        "xp": 90,
        "estimated_minutes": 12,
        "summary": "Construye un decorador `@reintentar(intentos=3)` real para proteger llamadas inestables a APIs.",
        "why_ai": "Las APIs de LLMs ocasionalmente fallan por rate-limits o red. Los decoradores permiten añadir reintentos, caché y logging a cualquier función sin ensuciar su lógica.",
        "lesson_md": """### Decoradores: superpoderes reutilizables
Un **decorador** es una función que envuelve a otra función para añadirle comportamiento antes o después de ejecutarse:

```python
from functools import wraps

def registrar(func):
    @wraps(func)  # Preserva __name__ y __doc__ originales
    def wrapper(*args, **kwargs):
        print(f"Llamando a {func.__name__}...")
        return func(*args, **kwargs)
    return wrapper

@registrar
def sumar(a, b):
    return a + b
```

Si el decorador **recibe argumentos** (como `@reintentar(intentos=3)`), se usa una función externa que retorna el decorador.""",
        "challenge_md": """Implementa el decorador parametrizado `reintentar(intentos: int = 3)`:

1. Debe usar `functools.wraps(func)` para preservar el nombre y docstring de la función decorada.
2. Ejecuta `func(*args, **kwargs)`. Si funciona, retorna su resultado inmediatamente.
3. Si lanza cualquier `Exception`, reintenta hasta haber ejecutado un total de `intentos` veces.
4. Si falla en el último intento, **vuelve a lanzar (`raise`)** la última excepción capturada.""",
        "starter_code": '''from functools import wraps


def reintentar(intentos: int = 3):
    """Decorador que reintenta una función si lanza una excepción."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    contador = {"n": 0}

    @reintentar(intentos=3)
    def llamada_inestable():
        contador["n"] += 1
        if contador["n"] < 3:
            raise ConnectionError("Timeout temporal")
        return "¡Conexión exitosa!"

    print(llamada_inestable())
''',
        "solution_code": '''from functools import wraps


def reintentar(intentos: int = 3):
    """Decorador que reintenta una función si lanza una excepción."""
    def decorador(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            ultimo_error = None
            for _ in range(intentos):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    ultimo_error = exc
            raise ultimo_error
        return wrapper
    return decorador
''',
        "fallback_hints": [
            "Un decorador con parámetros tiene 3 niveles: `def reintentar(intentos):` → `def decorador(func):` → `def wrapper(*args, **kwargs):`.",
            "Dentro de `wrapper`, haz un bucle `for _ in range(intentos):` con `try: return func(*args, **kwargs)` y `except Exception as e: ultimo_error = e`.",
            "Si el bucle termina sin retornar, ejecuta `raise ultimo_error`. ¡No olvides `@wraps(func)`!"
        ],
        "tests": [
            {
                "name": "Recuperación en el tercer intento",
                "description": "Debe reintentar y retornar el valor cuando eventualmente tiene éxito.",
                "code": """estado = {"veces": 0}

@reintentar(intentos=3)
def servicio(x):
    estado["veces"] += 1
    if estado["veces"] < 3:
        raise RuntimeError("Fallo temporal")
    return x * 10

assert servicio(5) == 50
assert estado["veces"] == 3
"""
            },
            {
                "name": "Propaga la excepción al agotar intentos",
                "description": "Si siempre falla, debe lanzar la excepción después de exactamente N intentos.",
                "code": """estado = {"veces": 0}

@reintentar(intentos=2)
def siempre_falla():
    estado["veces"] += 1
    raise ValueError("Error persistente")

try:
    siempre_falla()
    assert False, "Debió lanzar ValueError"
except ValueError as e:
    assert "persistente" in str(e)
    assert estado["veces"] == 2
"""
            },
            {
                "name": "Preserva metadatos con @wraps",
                "description": "El nombre original de la función debe mantenerse intacto.",
                "code": """@reintentar(intentos=2)
def mi_funcion_ia():
    '''Doc original'''
    return True

assert mi_funcion_ia.__name__ == "mi_funcion_ia", f"Nombre perdido: {mi_funcion_ia.__name__}"
assert mi_funcion_ia.__doc__ == "Doc original"
"""
            },
        ],
    },

    # =========================================================================
    # MÓDULO 2: POO & ARQUITECTURA LIMPIA
    # =========================================================================
    {
        "id": "m2_01_classes_properties",
        "module_id": "module_2",
        "order": 5,
        "title": "Clases Modernas, __init__ y @property",
        "difficulty": "Intermedio",
        "xp": 75,
        "estimated_minutes": 10,
        "summary": "Evoluciona el POO básico con encapsulación elegante usando `@property` y validaciones.",
        "why_ai": "Cuando construyes sesiones de chat o agentes, necesitas controlar el presupuesto de tokens y parámetros (como temperature entre 0 y 2) para evitar errores silenciosos.",
        "lesson_md": """### Encapsulación elegante en Python: `@property`
En vez de escribir `get_temperature()` y `set_temperature()` como en Java, Python usa `@property`:

```python
class ConfigIA:
    def __init__(self, temperature: float = 0.7):
        self.temperature = temperature  # ¡Llama automáticamente al setter!

    @property
    def temperature(self) -> float:
        return self._temperature

    @temperature.setter
    def temperature(self, valor: float) -> None:
        if not (0.0 <= valor <= 2.0):
            raise ValueError("temperature debe estar entre 0.0 y 2.0")
        self._temperature = valor
```""",
        "challenge_md": """Crea la clase `PresupuestoTokens`:

1. `__init__(self, limite: int)`: valida que `limite > 0` (si no, lanza `ValueError`). Inicializa `usados = 0`.
2. Método `consumir(self, cantidad: int) -> None`:
   - Si `cantidad < 0`, lanza `ValueError`.
   - Si `usados + cantidad > limite`, lanza `RuntimeError("Presupuesto excedido")`.
   - De lo contrario suma `cantidad` a los tokens usados.
3. Propiedad de solo lectura `@property def disponibles(self) -> int`: retorna `limite - usados`.
4. Propiedad de solo lectura `@property def porcentaje_uso(self) -> float`: retorna `round((usados / limite) * 100, 1)`.""",
        "starter_code": '''class PresupuestoTokens:
    """Controla el consumo de tokens de una sesión con un LLM."""

    def __init__(self, limite: int):
        # Escribe tu solución aquí
        pass


if __name__ == "__main__":
    p = PresupuestoTokens(1000)
    p.consumir(250)
    print(f"Disponibles: {p.disponibles}, Uso: {p.porcentaje_uso}%")
''',
        "solution_code": '''class PresupuestoTokens:
    """Controla el consumo de tokens de una sesión con un LLM."""

    def __init__(self, limite: int):
        if limite <= 0:
            raise ValueError("El límite debe ser mayor que 0")
        self.limite = limite
        self.usados = 0

    def consumir(self, cantidad: int) -> None:
        if cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        if self.usados + cantidad > self.limite:
            raise RuntimeError("Presupuesto excedido")
        self.usados += cantidad

    @property
    def disponibles(self) -> int:
        return self.limite - self.usados

    @property
    def porcentaje_uso(self) -> float:
        return round((self.usados / self.limite) * 100, 1)
''',
        "fallback_hints": [
            "Guarda `self.limite = limite` y `self.usados = 0` después de validar `if limite <= 0: raise ValueError(...)`.",
            "En `consumir`, verifica primero `cantidad < 0` (`ValueError`) y luego `self.usados + cantidad > self.limite` (`RuntimeError`).",
            "Define `@property def disponibles(self) -> int:` y `@property def porcentaje_uso(self) -> float:`."
        ],
        "tests": [
            {
                "name": "Consumo normal y propiedades calculadas",
                "description": "Calcula disponibles y porcentaje correctamente.",
                "code": """p = PresupuestoTokens(1000)
p.consumir(250)
p.consumir(100)
assert p.disponibles == 650
assert p.porcentaje_uso == 35.0
"""
            },
            {
                "name": "Exceder presupuesto lanza RuntimeError",
                "description": "No debe modificar usados si excede el límite.",
                "code": """p = PresupuestoTokens(100)
p.consumir(80)
try:
    p.consumir(30)
    assert False, "Debió lanzar RuntimeError"
except RuntimeError:
    assert p.disponibles == 20
"""
            },
            {
                "name": "Validaciones de valores inválidos",
                "description": "Límite <= 0 o consumo negativo lanzan ValueError.",
                "code": """for invalido in (0, -50):
    try:
        PresupuestoTokens(invalido)
        assert False, "Debió lanzar ValueError"
    except ValueError:
        pass

p = PresupuestoTokens(100)
try:
    p.consumir(-5)
    assert False, "Debió lanzar ValueError"
except ValueError:
    pass
"""
            },
        ],
    },
    {
        "id": "m2_02_inheritance_dunder",
        "module_id": "module_2",
        "order": 6,
        "title": "Herencia, Polimorfismo y Métodos Mágicos (__dunder__)",
        "difficulty": "Intermedio+",
        "xp": 85,
        "estimated_minutes": 12,
        "summary": "Diseña una jerarquía de mensajes de chat con polimorfismo y un historial que soporta `len()` e indexado.",
        "why_ai": "Todo chat con Gemini maneja mensajes con distintos roles (user, model, system) dentro de un contenedor de historial que debe poderse medir, iterar e imprimir limpio.",
        "lesson_md": """### Métodos Dunder: haz que tus clases se sientan nativas
Los métodos con doble guion bajo (`__len__`, `__repr__`, `__getitem__`) permiten que tus objetos funcionen con `len(obj)`, `obj[0]` o `print(obj)`:

```python
class Historial:
    def __init__(self):
        self._items = []

    def __len__(self) -> int:
        return len(self._items)

    def __getitem__(self, idx):
        return self._items[idx]
```

Con **herencia** y `super().__init__(...)`, las subclases extienden comportamiento sin duplicar código.""",
        "challenge_md": """Implementa las clases `Mensaje`, `MensajeSistema` y `HistorialChat`:

1. `Mensaje(rol: str, contenido: str)`:
   - Guarda `self.rol` y `self.contenido`.
   - Método `a_dict(self) -> dict`: retorna `{"role": self.rol, "content": self.contenido}`.
   - `__repr__(self) -> str`: retorna `f"Mensaje({self.rol!r}, {self.contenido!r})"`.
2. `MensajeSistema(Mensaje)`:
   - `__init__(self, instrucciones: str)`: usa `super().__init__("system", instrucciones)`.
3. `HistorialChat`:
   - `__init__(self)`: inicializa lista interna de mensajes vacía.
   - `agregar(self, mensaje: Mensaje) -> None`: agrega el mensaje al historial.
   - `__len__(self) -> int`: cantidad de mensajes.
   - `__getitem__(self, idx)`: retorna el mensaje en el índice `idx`.
   - `exportar(self) -> list[dict]`: retorna `[m.a_dict() for m in mensajes]`.""",
        "starter_code": '''class Mensaje:
    def __init__(self, rol: str, contenido: str):
        # Escribe tu solución aquí
        pass


class MensajeSistema(Mensaje):
    pass


class HistorialChat:
    pass


if __name__ == "__main__":
    chat = HistorialChat()
    chat.agregar(MensajeSistema("Eres un mentor experto en Python"))
    chat.agregar(Mensaje("user", "¿Qué es polimorfismo?"))
    print(len(chat), chat[0], chat.exportar())
''',
        "solution_code": '''class Mensaje:
    def __init__(self, rol: str, contenido: str):
        self.rol = rol
        self.contenido = contenido

    def a_dict(self) -> dict:
        return {"role": self.rol, "content": self.contenido}

    def __repr__(self) -> str:
        return f"Mensaje({self.rol!r}, {self.contenido!r})"


class MensajeSistema(Mensaje):
    def __init__(self, instrucciones: str):
        super().__init__("system", instrucciones)


class HistorialChat:
    def __init__(self):
        self._mensajes: list[Mensaje] = []

    def agregar(self, mensaje: Mensaje) -> None:
        self._mensajes.append(mensaje)

    def __len__(self) -> int:
        return len(self._mensajes)

    def __getitem__(self, idx):
        return self._mensajes[idx]

    def exportar(self) -> list[dict]:
        return [m.a_dict() for m in self._mensajes]
''',
        "fallback_hints": [
            "En `MensajeSistema.__init__(self, instrucciones: str)`, llama `super().__init__('system', instrucciones)`.",
            "En `HistorialChat`, guarda `self._mensajes = []` y delega `__len__` y `__getitem__` a esa lista.",
            "En `Mensaje.__repr__`, usa `!r` dentro del f-string: `f\"Mensaje({self.rol!r}, {self.contenido!r})\"`."
        ],
        "tests": [
            {
                "name": "Mensaje y herencia de MensajeSistema",
                "description": "MensajeSistema hereda de Mensaje con rol 'system'.",
                "code": """ms = MensajeSistema("Sé conciso")
assert isinstance(ms, Mensaje)
assert ms.rol == "system"
assert ms.a_dict() == {"role": "system", "content": "Sé conciso"}
assert repr(ms) == "Mensaje('system', 'Sé conciso')"
"""
            },
            {
                "name": "HistorialChat soporta len(), indexado y exportar()",
                "description": "Debe comportarse como una colección Pythonic.",
                "code": """chat = HistorialChat()
chat.agregar(MensajeSistema("Ayuda con Python"))
chat.agregar(Mensaje("user", "Hola"))
chat.agregar(Mensaje("model", "¡Hola!"))
assert len(chat) == 3
assert chat[1].contenido == "Hola"
assert chat[-1].rol == "model"
assert chat.exportar() == [
    {"role": "system", "content": "Ayuda con Python"},
    {"role": "user", "content": "Hola"},
    {"role": "model", "content": "¡Hola!"},
]
"""
            },
        ],
    },
    {
        "id": "m2_03_dataclasses_composition",
        "module_id": "module_2",
        "order": 7,
        "title": "Dataclasses y Composición (Adiós código repetitivo)",
        "difficulty": "Intermedio+",
        "xp": 85,
        "estimated_minutes": 10,
        "summary": "Modela documentos y un pipeline de procesamiento usando `@dataclass` y composición.",
        "why_ai": "En sistemas modernos de IA (RAG, pipelines de datos), los documentos, chunks y resultados se modelan con `@dataclass` o Pydantic, combinando pasos pequeños por composición.",
        "lesson_md": """### `@dataclass`: clases limpias en 5 líneas
`@dataclass` genera automáticamente `__init__`, `__repr__` y `__eq__`:

```python
from dataclasses import dataclass, field

@dataclass
class Documento:
    id: str
    texto: str
    etiquetas: list[str] = field(default_factory=list)
```

Y con **composición**, un objeto `Pipeline` recibe una lista de pasos (funciones o procesadores) y los encadena — mucho más flexible que crear 10 niveles de herencia.""",
        "challenge_md": """1. Crea el `@dataclass` llamado `Documento` con:
   - `titulo: str`
   - `contenido: str`
   - `palabras: int` (calculado automáticamente en `__post_init__` como `len(self.contenido.split())`, sin requerirlo en el constructor: usa `field(init=False)`).
2. Crea la clase `PipelineTexto`:
   - `__init__(self, pasos: list)`: recibe una lista de funciones que toman un `str` y devuelven un `str`.
   - `procesar(self, doc: Documento) -> Documento`: aplica cada paso en orden sobre `doc.contenido` y retorna un **nuevo** `Documento` con el mismo `titulo` y el contenido transformado.""",
        "starter_code": '''from dataclasses import dataclass, field


@dataclass
class Documento:
    # Define los campos y __post_init__ aquí
    pass


class PipelineTexto:
    # Define __init__ y procesar aquí
    pass


if __name__ == "__main__":
    doc = Documento("Notas IA", "  Python   y Gemini  ")
    pipe = PipelineTexto([str.strip, str.lower])
    limpio = pipe.procesar(doc)
    print(limpio)
''',
        "solution_code": '''from dataclasses import dataclass, field


@dataclass
class Documento:
    titulo: str
    contenido: str
    palabras: int = field(init=False)

    def __post_init__(self) -> None:
        self.palabras = len(self.contenido.split())


class PipelineTexto:
    def __init__(self, pasos: list):
        self.pasos = list(pasos)

    def procesar(self, doc: Documento) -> Documento:
        texto = doc.contenido
        for paso in self.pasos:
            texto = paso(texto)
        return Documento(titulo=doc.titulo, contenido=texto)
''',
        "fallback_hints": [
            "En `Documento`, declara `palabras: int = field(init=False)` y defínelo dentro de `def __post_init__(self): self.palabras = len(self.contenido.split())`.",
            "En `PipelineTexto.procesar`, empieza con `texto = doc.contenido`, recórrelo con `for paso in self.pasos: texto = paso(texto)`.",
            "Retorna un nuevo `Documento(doc.titulo, texto)` para que también recalcule `palabras` automáticamente."
        ],
        "tests": [
            {
                "name": "Documento calcula palabras en __post_init__",
                "description": "No debe pedir 'palabras' en __init__ y debe calcularlo solo.",
                "code": """d = Documento("Guía", "Aprender Python rápido y bien")
assert d.titulo == "Guía"
assert d.palabras == 5
"""
            },
            {
                "name": "PipelineTexto encadena transformaciones sin mutar el original",
                "description": "Aplica pasos secuenciales y retorna un nuevo Documento.",
                "code": """d = Documento("Prompt", "  HOLA   MUNDO   IA  ")
quitar_dobles = lambda s: " ".join(s.split())
pipe = PipelineTexto([str.strip, str.lower, quitar_dobles])
res = pipe.procesar(d)
assert res.contenido == "hola mundo ia"
assert res.palabras == 3
assert d.contenido == "  HOLA   MUNDO   IA  "
"""
            },
        ],
    },
    {
        "id": "m2_04_exceptions_context_managers",
        "module_id": "module_2",
        "order": 8,
        "title": "Excepciones Personalizadas y Context Managers (`with`)",
        "difficulty": "Avanzado",
        "xp": 95,
        "estimated_minutes": 12,
        "summary": "Crea un temporizador profesional usable con `with` y excepciones específicas de dominio.",
        "why_ai": "Al llamar modelos de IA o abrir conexiones a bases vectoriales, los Context Managers garantizan que siempre midas latencia y cierres recursos incluso si ocurre un error.",
        "lesson_md": """### El protocolo `with` (`__enter__` y `__exit__`)
Seguro has usado `with open("datos.txt") as f:`. Tú puedes crear tus propios Context Managers implementando `__enter__` y `__exit__`:

```python
import time

class Medidor:
    def __enter__(self):
        self._inicio = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.duracion_ms = (time.perf_counter() - self._inicio) * 1000
        return False  # False = no suprime excepciones reales
```

Y las **excepciones personalizadas** (`class MiError(Exception): pass`) hacen que tus fallos sean claros y fáciles de atrapar.""",
        "challenge_md": """1. Crea la excepción personalizada `LatenciaExcedidaError(Exception)` que guarde el atributo `self.duracion_ms` (además de pasar un mensaje descriptivo a `super().__init__`).
2. Crea el Context Manager `VigilarLatencia(max_ms: float)`:
   - En `__enter__`: guarda el tiempo inicial con `time.perf_counter()` y retorna `self`.
   - En `__exit__(self, exc_type, exc_val, exc_tb)`:
     - Calcula `self.duracion_ms = round((time.perf_counter() - self._inicio) * 1000, 2)`.
     - Si **no** ocurrió otra excepción dentro del bloque (`exc_type is None`) y `self.duracion_ms > self.max_ms`, lanza `LatenciaExcedidaError(self.duracion_ms)`.
     - Si ocurrió otra excepción dentro del bloque, no la ocultes (retorna `False`).""",
        "starter_code": '''import time


class LatenciaExcedidaError(Exception):
    def __init__(self, duracion_ms: float):
        # Escribe tu solución aquí
        pass


class VigilarLatencia:
    def __init__(self, max_ms: float):
        # Escribe tu solución aquí
        pass


if __name__ == "__main__":
    with VigilarLatencia(max_ms=500) as v:
        time.sleep(0.02)
    print(f"Completado en {v.duracion_ms} ms")
''',
        "solution_code": '''import time


class LatenciaExcedidaError(Exception):
    def __init__(self, duracion_ms: float):
        self.duracion_ms = duracion_ms
        super().__init__(f"Latencia excedida: {duracion_ms} ms")


class VigilarLatencia:
    def __init__(self, max_ms: float):
        self.max_ms = max_ms
        self.duracion_ms = 0.0
        self._inicio = 0.0

    def __enter__(self):
        self._inicio = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.duracion_ms = round((time.perf_counter() - self._inicio) * 1000, 2)
        if exc_type is None and self.duracion_ms > self.max_ms:
            raise LatenciaExcedidaError(self.duracion_ms)
        return False
''',
        "fallback_hints": [
            "En `LatenciaExcedidaError.__init__`, asigna `self.duracion_ms = duracion_ms` y llama `super().__init__(f'Latencia excedida: {duracion_ms} ms')`.",
            "En `__enter__`, guarda `self._inicio = time.perf_counter()` y haz `return self`.",
            "En `__exit__`, verifica `if exc_type is None and self.duracion_ms > self.max_ms: raise LatenciaExcedidaError(self.duracion_ms)`."
        ],
        "tests": [
            {
                "name": "Ejecución dentro del límite",
                "description": "Registra duracion_ms sin lanzar error.",
                "code": """with VigilarLatencia(max_ms=500) as v:
    x = sum(range(1000))
assert v.duracion_ms >= 0
assert v.duracion_ms < 500
"""
            },
            {
                "name": "Exceder max_ms lanza LatenciaExcedidaError",
                "description": "Debe lanzar la excepción personalizada con duracion_ms.",
                "code": """import time
try:
    with VigilarLatencia(max_ms=10):
        time.sleep(0.03)
    assert False, "Debió lanzar LatenciaExcedidaError"
except LatenciaExcedidaError as err:
    assert err.duracion_ms > 10
"""
            },
            {
                "name": "No oculta errores internos del bloque",
                "description": "Si el código dentro del with lanza ZeroDivisionError, debe propagarse.",
                "code": """try:
    with VigilarLatencia(max_ms=1):
        _ = 1 / 0
    assert False, "Debió propagar ZeroDivisionError"
except ZeroDivisionError:
    pass
"""
            },
        ],
    },

    # =========================================================================
    # MÓDULO 3: PYTHON NIVEL MASTER
    # =========================================================================
    {
        "id": "m3_01_generators",
        "module_id": "module_3",
        "order": 9,
        "title": "Generadores (`yield`) y Streaming Eficiente",
        "difficulty": "Avanzado",
        "xp": 95,
        "estimated_minutes": 10,
        "summary": "Procesa flujos de texto por lotes usando `yield` sin saturar la memoria RAM.",
        "why_ai": "Las respuestas en tiempo real (streaming) de Gemini y la carga de datasets gigantes de entrenamiento funcionan con generadores (`yield`).",
        "lesson_md": """### Memoria constante con `yield`
Una función normal con `return` construye toda la lista en memoria de golpe. Un **generador** con `yield` produce un elemento a la vez bajo demanda (*lazy evaluation*):

```python
def leer_lotes(items: list, tamano: int):
    for i in range(0, len(items), tamano):
        yield items[i : i + tamano]

gen = leer_lotes([1, 2, 3, 4, 5], 2)
next(gen)  # [1, 2]
next(gen)  # [3, 4]
```
Puedes comprobar si algo es un generador porque responde a `next(gen)` y ocupa casi 0 bytes extra.""",
        "challenge_md": """Implementa el generador `fragmentar_texto(texto: str, max_palabras: int, solapamiento: int = 0)`:

1. Si `max_palabras <= 0` o `solapamiento < 0` o `solapamiento >= max_palabras`, lanza `ValueError`.
2. Divide `texto.split()` en fragmentos (chunks) de hasta `max_palabras` palabras unidos con `" "`.
3. Avanza cada ventana en `paso = max_palabras - solapamiento` palabras y produce cada fragmento con `yield`.
4. Si el texto está vacío (sin palabras), no produce ningún fragmento.
5. Si ya se alcanzó el final del texto en un fragmento, detente (no emitas sub-fragmentos redundantes del mismo final).""",
        "starter_code": '''def fragmentar_texto(texto: str, max_palabras: int, solapamiento: int = 0):
    """Generador que divide un texto en chunks con solapamiento para IA/RAG."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    doc = "uno dos tres cuatro cinco seis siete"
    for chunk in fragmentar_texto(doc, max_palabras=4, solapamiento=1):
        print("CHUNK:", chunk)
''',
        "solution_code": '''def fragmentar_texto(texto: str, max_palabras: int, solapamiento: int = 0):
    """Generador que divide un texto en chunks con solapamiento para IA/RAG."""
    if max_palabras <= 0 or solapamiento < 0 or solapamiento >= max_palabras:
        raise ValueError("Parámetros de fragmentación inválidos")

    palabras = texto.split()
    if not palabras:
        return

    paso = max_palabras - solapamiento
    for inicio in range(0, len(palabras), paso):
        trozo = palabras[inicio : inicio + max_palabras]
        yield " ".join(trozo)
        if inicio + max_palabras >= len(palabras):
            break
''',
        "fallback_hints": [
            "Valida primero los parámetros al principio de la función. Luego haz `palabras = texto.split()`.",
            "Usa `paso = max_palabras - solapamiento` y recorre `for inicio in range(0, len(palabras), paso):`.",
            "Haz `yield ' '.join(palabras[inicio : inicio + max_palabras])` y agrega `if inicio + max_palabras >= len(palabras): break` para evitar colas repetidas."
        ],
        "tests": [
            {
                "name": "Es un generador real (yield)",
                "description": "Debe retornar un objeto generador iterable con next().",
                "code": """import types
g = fragmentar_texto("a b c d", 2)
assert isinstance(g, types.GeneratorType), "Debe usar yield para ser un generador"
assert next(g) == "a b"
assert next(g) == "c d"
"""
            },
            {
                "name": "Solapamiento correcto sin colas redundantes",
                "description": "Ventana de 4 con solapamiento 1 sobre 7 palabras.",
                "code": """res = list(fragmentar_texto("uno dos tres cuatro cinco seis siete", 4, 1))
assert res == ["uno dos tres cuatro", "cuatro cinco seis siete"], f"Obtuve {res}"
"""
            },
            {
                "name": "Validación de parámetros y texto vacío",
                "description": "Texto vacío no produce nada; parámetros inválidos lanzan ValueError.",
                "code": """assert list(fragmentar_texto("   ", 3)) == []
try:
    list(fragmentar_texto("hola mundo", 3, 3))
    assert False, "Debió lanzar ValueError cuando solapamiento >= max_palabras"
except ValueError:
    pass
"""
            },
        ],
    },
    {
        "id": "m3_02_collections_json",
        "module_id": "module_3",
        "order": 10,
        "title": "Procesamiento de Datos con `collections` y `json`",
        "difficulty": "Avanzado",
        "xp": 90,
        "estimated_minutes": 10,
        "summary": "Extrae métricas clave y palabras frecuentes de logs JSON usando `Counter` y `defaultdict`.",
        "why_ai": "Evaluar respuestas de modelos, analizar logs de conversación y preparar vocabularios/NLP requiere dominar `collections` y `json` sin bucles torpes.",
        "lesson_md": """### Herramientas de la biblioteca estándar que ahorran horas
El módulo `collections` resuelve patrones clásicos en 1 línea:

```python
from collections import Counter, defaultdict

conteo = Counter(["python", "ia", "python", "gemini"])
conteo.most_common(2)  # [('python', 2), ('ia', 1)]

grupos = defaultdict(list)
grupos["error"].append("timeout")  # ¡No falla si la clave no existe!
```

Y con `json.loads(cadena)` conviertes strings JSON en diccionarios Python.""",
        "challenge_md": """Implementa `analizar_logs_json(lineas_json: list[str], top_n: int = 3) -> dict`:

Cada string de `lineas_json` es un JSON como `'{"usuario": "ana", "modelo": "flash", "tokens": 120}'`.
(Si una línea tiene JSON inválido, **ignórala** sin fallar).
Retorna un diccionario con:
- `"total_validos"`: cantidad de líneas JSON válidas procesadas.
- `"tokens_por_usuario"`: `dict` con la suma total de `"tokens"` por cada `"usuario"`.
- `"top_modelos"`: lista de tuplas `(modelo, conteo)` de los `top_n` modelos más usados (usando `Counter.most_common(top_n)`).""",
        "starter_code": '''import json
from collections import Counter, defaultdict


def analizar_logs_json(lineas_json: list[str], top_n: int = 3) -> dict:
    """Agrega métricas de consumo de IA desde logs JSON Lines."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    logs = [
        '{"usuario": "alex", "modelo": "flash", "tokens": 120}',
        'esto no es json',
        '{"usuario": "alex", "modelo": "pro", "tokens": 300}',
    ]
    print(analizar_logs_json(logs))
''',
        "solution_code": '''import json
from collections import Counter, defaultdict


def analizar_logs_json(lineas_json: list[str], top_n: int = 3) -> dict:
    """Agrega métricas de consumo de IA desde logs JSON Lines."""
    tokens_por_usuario: dict[str, int] = defaultdict(int)
    modelos: Counter[str] = Counter()
    validos = 0

    for linea in lineas_json:
        try:
            evento = json.loads(linea)
        except json.JSONDecodeError:
            continue
        validos += 1
        tokens_por_usuario[evento["usuario"]] += int(evento["tokens"])
        modelos[evento["modelo"]] += 1

    return {
        "total_validos": validos,
        "tokens_por_usuario": dict(tokens_por_usuario),
        "top_modelos": modelos.most_common(top_n),
    }
''',
        "fallback_hints": [
            "Envuelve `json.loads(linea)` en un bloque `try ... except json.JSONDecodeError: continue`.",
            "Usa `defaultdict(int)` para acumular `tokens_por_usuario[evento['usuario']] += evento['tokens']`.",
            "Usa `Counter()` para contar los modelos y retorna `modelos.most_common(top_n)`."
        ],
        "tests": [
            {
                "name": "Procesa logs válidos e ignora corruptos",
                "description": "Debe sumar tokens por usuario y contar top modelos.",
                "code": """logs = [
    '{"usuario": "ana", "modelo": "flash", "tokens": 100}',
    'CORRUPTO {{{',
    '{"usuario": "luis", "modelo": "pro", "tokens": 250}',
    '{"usuario": "ana", "modelo": "flash", "tokens": 50}',
]
res = analizar_logs_json(logs, top_n=2)
assert res["total_validos"] == 3
assert res["tokens_por_usuario"] == {"ana": 150, "luis": 250}
assert res["top_modelos"] == [("flash", 2), ("pro", 1)]
"""
            },
            {
                "name": "Lista vacía o solo errores",
                "description": "Debe retornar conteos en cero sin lanzar excepción.",
                "code": """res = analizar_logs_json(["mal", "peor"])
assert res == {"total_validos": 0, "tokens_por_usuario": {}, "top_modelos": []}
"""
            },
        ],
    },
    {
        "id": "m3_03_sqlite_safe",
        "module_id": "module_3",
        "order": 11,
        "title": "SQLite Profesional y Seguro contra SQL Injection",
        "difficulty": "Avanzado",
        "xp": 100,
        "estimated_minutes": 12,
        "summary": "Construye una memoria persistente en SQLite usando consultas parametrizadas (upgrade del SQL intermedio).",
        "why_ai": "Los agentes de IA necesitan memoria a largo plazo (guardar hechos, conversaciones y preferencias del usuario). SQLite viene integrado en Python y es ultrarrápido.",
        "lesson_md": """### SQL limpio, seguro y sin SQL Injection
**NUNCA** construyas queries con f-strings (`f"WHERE clave = '{k}'"`). Usa siempre **placeholders `?`**:

```python
import sqlite3

conn = sqlite3.connect(":memory:")  # Base en RAM ideal para tests
conn.execute("CREATE TABLE notas (id INTEGER PRIMARY KEY, texto TEXT)")
conn.execute("INSERT INTO notas (texto) VALUES (?)", ("Mi nota",))
conn.commit()
```
Pasar los valores en una tupla `(valor,)` garantiza seguridad total y manejo automático de comillas.""",
        "challenge_md": """Implementa la clase `MemoriaAgente` usando `sqlite3`:

1. `__init__(self, ruta_db: str = ":memory:")`: conecta a SQLite y crea la tabla `memorias(clave TEXT PRIMARY KEY, valor TEXT NOT NULL)` si no existe.
2. `guardar(self, clave: str, valor: str) -> None`: inserta o actualiza (`INSERT OR REPLACE`) de forma parametrizada y hace `commit()`.
3. `obtener(self, clave: str) -> str | None`: retorna el `valor` asociado a `clave`, o `None` si no existe.
4. `buscar(self, texto: str) -> list[tuple[str, str]]`: retorna todas las parejas `(clave, valor)` donde `clave` o `valor` contengan `texto` (usa `LIKE ?` con `f"%{texto}%"`), ordenadas por `clave ASC`.""",
        "starter_code": '''import sqlite3


class MemoriaAgente:
    """Memoria persistente clave-valor sobre SQLite para un Agente IA."""

    def __init__(self, ruta_db: str = ":memory:"):
        # Escribe tu solución aquí
        pass


if __name__ == "__main__":
    mem = MemoriaAgente()
    mem.guardar("lenguaje", "Python 3.14")
    mem.guardar("objetivo", "Dominar Python con Gemini IA")
    print(mem.obtener("lenguaje"))
    print(mem.buscar("Python"))
''',
        "solution_code": '''import sqlite3


class MemoriaAgente:
    """Memoria persistente clave-valor sobre SQLite para un Agente IA."""

    def __init__(self, ruta_db: str = ":memory:"):
        self.conn = sqlite3.connect(ruta_db)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS memorias (clave TEXT PRIMARY KEY, valor TEXT NOT NULL)"
        )
        self.conn.commit()

    def guardar(self, clave: str, valor: str) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO memorias (clave, valor) VALUES (?, ?)",
            (clave, valor),
        )
        self.conn.commit()

    def obtener(self, clave: str) -> str | None:
        fila = self.conn.execute(
            "SELECT valor FROM memorias WHERE clave = ?", (clave,)
        ).fetchone()
        return fila[0] if fila else None

    def buscar(self, texto: str) -> list[tuple[str, str]]:
        patron = f"%{texto}%"
        filas = self.conn.execute(
            "SELECT clave, valor FROM memorias WHERE clave LIKE ? OR valor LIKE ? ORDER BY clave ASC",
            (patron, patron),
        ).fetchall()
        return [(r[0], r[1]) for r in filas]
''',
        "fallback_hints": [
            "Guarda `self.conn = sqlite3.connect(ruta_db)` y ejecuta `CREATE TABLE IF NOT EXISTS memorias (clave TEXT PRIMARY KEY, valor TEXT NOT NULL)`.",
            "Para guardar/actualizar usa `INSERT OR REPLACE INTO memorias (clave, valor) VALUES (?, ?)` y recuerda hacer `self.conn.commit()`.",
            "En `buscar`, crea `patron = f'%{texto}%'` y pasa `(patron, patron)` en `WHERE clave LIKE ? OR valor LIKE ? ORDER BY clave ASC`."
        ],
        "tests": [
            {
                "name": "Guardar, sobrescribir y obtener",
                "description": "Debe insertar, actualizar la misma clave y devolver None si no existe.",
                "code": """m = MemoriaAgente()
assert m.obtener("inexistente") is None
m.guardar("nivel", "intermedio")
assert m.obtener("nivel") == "intermedio"
m.guardar("nivel", "master")
assert m.obtener("nivel") == "master"
"""
            },
            {
                "name": "Búsqueda ordenada y resistente a caracteres especiales",
                "description": "Debe buscar por clave/valor y soportar comillas sin romperse.",
                "code": """m = MemoriaAgente()
m.guardar("z_ia", "Gemini y Python")
m.guardar("a_curso", "Python Master's Path")
m.guardar("otra", "JavaScript")
res = m.buscar("Python")
assert res == [("a_curso", "Python Master's Path"), ("z_ia", "Gemini y Python")], f"Obtuve {res}"
# Intento clásico de SQL Injection no debe romper ni borrar la tabla
assert m.obtener("' OR '1'='1") is None
"""
            },
        ],
    },
    {
        "id": "m3_04_registry_pattern",
        "module_id": "module_3",
        "order": 12,
        "title": "Patrón Registry con Decoradores (Base de Plugins y Tools)",
        "difficulty": "Master",
        "xp": 110,
        "estimated_minutes": 14,
        "summary": "Crea un registro dinámico de herramientas usando decoradores, igual que los SDKs de agentes IA.",
        "why_ai": "Así es exactamente como funcionan `@tool` en LangChain, FastAPI `@app.get` y los registros de Function Calling en Gemini: funciones Python que se auto-registran con su nombre y descripción.",
        "lesson_md": """### El patrón Registry: arquitectura extensible sin `if/elif` infinitos
En vez de escribir un `if accion == "sumar": ... elif accion == "buscar": ...`, un **Registry** guarda funciones en un diccionario usando un decorador:

```python
class Registro:
    def __init__(self):
        self._items = {}

    def registrar(self, nombre: str):
        def deco(func):
            self._items[nombre] = func
            return func
        return deco
```
Cualquier desarrollador puede añadir nuevas herramientas en 3 líneas sin tocar el motor central.""",
        "challenge_md": """Implementa la clase `RegistroHerramientas`:

1. `__init__(self)`: inicializa un diccionario interno de herramientas.
2. `tool(self, nombre: str | None = None)`: decorador que registra la función bajo `nombre` (o `func.__name__` si `nombre` es `None`), guardando también su docstring limpio `(func.__doc__ or "").strip()`. Debe retornar `func` sin alterarla.
3. `listar(self) -> list[dict]`: retorna una lista de diccionarios `{"nombre": ..., "descripcion": ...}` ordenada alfabéticamente por `"nombre"`.
4. `ejecutar(self, nombre: str, **kwargs)`: busca la herramienta por `nombre` (si no existe, lanza `KeyError`) y retorna el resultado de llamarla con `**kwargs`.""",
        "starter_code": '''class RegistroHerramientas:
    """Registro dinámico de herramientas Python para un Agente IA."""

    def __init__(self):
        # Escribe tu solución aquí
        pass


if __name__ == "__main__":
    reg = RegistroHerramientas()

    @reg.tool()
    def sumar(a: int, b: int) -> int:
        """Suma dos números enteros."""
        return a + b

    print(reg.listar())
    print(reg.ejecutar("sumar", a=7, b=5))
''',
        "solution_code": '''class RegistroHerramientas:
    """Registro dinámico de herramientas Python para un Agente IA."""

    def __init__(self):
        self._tools: dict[str, dict] = {}

    def tool(self, nombre: str | None = None):
        def decorador(func):
            clave = nombre or func.__name__
            self._tools[clave] = {
                "func": func,
                "descripcion": (func.__doc__ or "").strip(),
            }
            return func
        return decorador

    def listar(self) -> list[dict]:
        return [
            {"nombre": k, "descripcion": self._tools[k]["descripcion"]}
            for k in sorted(self._tools.keys())
        ]

    def ejecutar(self, nombre: str, **kwargs):
        if nombre not in self._tools:
            raise KeyError(f"Herramienta desconocida: {nombre}")
        return self._tools[nombre]["func"](**kwargs)
''',
        "fallback_hints": [
            "En `tool(self, nombre=None)`, devuelve un decorador interno `def decorador(func):` que calcula `clave = nombre or func.__name__`.",
            "Guarda la función y su descripción `(func.__doc__ or '').strip()` en `self._tools[clave]` y retorna `func`.",
            "En `listar()`, ordena las claves con `sorted(self._tools.keys())`."
        ],
        "tests": [
            {
                "name": "Registro automático y con nombre personalizado",
                "description": "Soporta @reg.tool() y @reg.tool('alias').",
                "code": """reg = RegistroHerramientas()

@reg.tool()
def multiplicar(x: int, y: int) -> int:
    '''Multiplica dos números.'''
    return x * y

@reg.tool("saludo")
def fn_saludar(usuario: str) -> str:
    '''Saluda a un usuario.'''
    return f"Hola {usuario}"

assert reg.listar() == [
    {"nombre": "multiplicar", "descripcion": "Multiplica dos números."},
    {"nombre": "saludo", "descripcion": "Saluda a un usuario."},
]
assert reg.ejecutar("multiplicar", x=6, y=7) == 42
assert reg.ejecutar("saludo", usuario="Master") == "Hola Master"
"""
            },
            {
                "name": "Herramienta inexistente lanza KeyError",
                "description": "Debe lanzar KeyError si se pide una tool no registrada.",
                "code": """reg = RegistroHerramientas()
try:
    reg.ejecutar("no_existe")
    assert False, "Debió lanzar KeyError"
except KeyError:
    pass
"""
            },
        ],
    },

    # =========================================================================
    # MÓDULO 4: DATOS, APIS & ASINCRONÍA
    # =========================================================================
    {
        "id": "m4_01_pydantic_schemas",
        "module_id": "module_4",
        "order": 13,
        "title": "Validación Estricta de Esquemas con Pydantic",
        "difficulty": "Avanzado",
        "xp": 100,
        "estimated_minutes": 10,
        "summary": "Valida y limpia respuestas JSON de un LLM usando `pydantic.BaseModel` (ya instalado en tu Python).",
        "why_ai": "Los modelos de IA a veces devuelven strings donde esperabas números o campos fuera de rango. Pydantic es el estándar mundial para Structured Outputs en Python + IA.",
        "lesson_md": """### Pydantic: escudo contra datos sucios de APIs y LLMs
Con `pydantic` defines un modelo tipado y él valida, convierte tipos y genera JSON Schema automáticamente:

```python
from pydantic import BaseModel, Field

class Resumen(BaseModel):
    titulo: str = Field(min_length=3)
    puntaje: int = Field(ge=1, le=10)
    tags: list[str] = Field(default_factory=list)

obj = Resumen.model_validate({"titulo": "Python", "puntaje": "9"})
# obj.puntaje == 9 (convertido a int automáticamente)
```""",
        "challenge_md": """Usa `pydantic` (`BaseModel`, `Field`, `ValidationError`) para implementar:

1. El modelo `RespuestaClasificacion(BaseModel)`:
   - `categoria: str` (mínimo 2 caracteres)
   - `confianza: float` (entre `0.0` y `1.0` inclusive, usa `Field(ge=0.0, le=1.0)`)
   - `requiere_humano: bool = False`
2. La función `validar_salida_llm(json_texto: str) -> tuple[RespuestaClasificacion | None, str | None]`:
   - Intenta validar el string JSON usando `RespuestaClasificacion.model_validate_json(json_texto)`.
   - Si es válido, retorna `(modelo, None)`.
   - Si falla (`ValidationError`), retorna `(None, str(error))`.""",
        "starter_code": '''from pydantic import BaseModel, Field, ValidationError


class RespuestaClasificacion(BaseModel):
    # Define los campos con validaciones aquí
    pass


def validar_salida_llm(json_texto: str) -> tuple[RespuestaClasificacion | None, str | None]:
    """Valida una respuesta JSON de un LLM devolviendo (modelo, error)."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    ok, err = validar_salida_llm('{"categoria": "ventas", "confianza": 0.92}')
    print("OK:", ok, "ERR:", err)
''',
        "solution_code": '''from pydantic import BaseModel, Field, ValidationError


class RespuestaClasificacion(BaseModel):
    categoria: str = Field(min_length=2)
    confianza: float = Field(ge=0.0, le=1.0)
    requiere_humano: bool = False


def validar_salida_llm(json_texto: str) -> tuple[RespuestaClasificacion | None, str | None]:
    """Valida una respuesta JSON de un LLM devolviendo (modelo, error)."""
    try:
        modelo = RespuestaClasificacion.model_validate_json(json_texto)
        return modelo, None
    except ValidationError as exc:
        return None, str(exc)
''',
        "fallback_hints": [
            "Define `categoria: str = Field(min_length=2)`, `confianza: float = Field(ge=0.0, le=1.0)` y `requiere_humano: bool = False`.",
            "Dentro de `validar_salida_llm`, usa `try: return RespuestaClasificacion.model_validate_json(json_texto), None`.",
            "En el bloque `except ValidationError as exc:`, retorna `None, str(exc)`."
        ],
        "tests": [
            {
                "name": "JSON válido con valor por defecto",
                "description": "Valida correctamente y rellena requiere_humano=False.",
                "code": """modelo, err = validar_salida_llm('{"categoria": "soporte", "confianza": 0.85}')
assert err is None
assert modelo is not None
assert modelo.categoria == "soporte"
assert modelo.confianza == 0.85
assert modelo.requiere_humano is False
"""
            },
            {
                "name": "Rechaza confianza fuera de rango (> 1.0)",
                "description": "Debe devolver (None, mensaje_de_error).",
                "code": """modelo, err = validar_salida_llm('{"categoria": "ventas", "confianza": 1.5}')
assert modelo is None
assert err is not None and len(err) > 0
"""
            },
            {
                "name": "Rechaza JSON mal formado o categoría muy corta",
                "description": "ValidationError captura ambos casos limpiamente.",
                "code": """m1, e1 = validar_salida_llm('{"categoria": "a", "confianza": 0.5}')
assert m1 is None and e1 is not None
m2, e2 = validar_salida_llm('{json roto')
assert m2 is None and e2 is not None
"""
            },
        ],
    },
    {
        "id": "m4_02_api_resilience",
        "module_id": "module_4",
        "order": 14,
        "title": "Cliente REST Resiliente & Exponential Backoff",
        "difficulty": "Avanzado",
        "xp": 105,
        "estimated_minutes": 12,
        "summary": "Construye un manejador de llamadas HTTP que reintenta inteligentemente solo errores recuperables (429/5xx).",
        "why_ai": "Cuando consumes la API de Gemini en producción, un error 429 (Rate Limit) o 503 se resuelve esperando con backoff exponencial, mientras que un 401 (API Key inválida) debe fallar de inmediato.",
        "lesson_md": """### Reintentos inteligentes en APIs
No todos los errores HTTP se tratan igual:
- **429 (Too Many Requests)** y **500..599 (Error de servidor)**: son temporales → **reintentar** con espera creciente (*exponential backoff*: `base * (2 ** intento)`).
- **400, 401, 403, 404 (Error del cliente)**: reintentar no sirve → **fallar de inmediato**.

Inyectar la función `ejecutor_http` y `dormir` como parámetros hace que tu código sea 100% testeable sin depender de internet.""",
        "challenge_md": """Implementa `llamar_api_resiliente(ejecutor_http, max_intentos: int = 3, espera_base: float = 0.5, dormir=None) -> dict`:

- `ejecutor_http()` es una función sin argumentos que retorna una tupla `(status_code: int, payload: dict)`.
- Si `dormir` es `None`, usa `lambda s: None` (para tests rápidos) o una función `dormir(segundos)` si se provee.
- Reglas:
  1. Si `status_code == 200`, retorna `payload` inmediatamente.
  2. Si `status_code` es `429` o `>= 500` y aún quedan intentos, llama a `dormir(espera_base * (2 ** intento))` (donde `intento` empieza en `0`) y reintenta.
  3. Si `status_code` es otro error (ej. `400`, `401`, `404`), lanza `RuntimeError(f"Error HTTP {status_code}")` inmediatamente **sin** reintentar.
  4. Si se agotan todos los intentos con errores recuperables, lanza `RuntimeError(f"Agotados los intentos. Último HTTP {status_code}")`.""",
        "starter_code": '''def llamar_api_resiliente(
    ejecutor_http,
    max_intentos: int = 3,
    espera_base: float = 0.5,
    dormir=None,
) -> dict:
    """Ejecuta una llamada HTTP con backoff exponencial en errores 429/5xx."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    respuestas = iter([(429, {}), (503, {}), (200, {"ok": True})])
    esperas = []
    res = llamar_api_resiliente(lambda: next(respuestas), dormir=esperas.append)
    print("Resultado:", res, "Esperas:", esperas)
''',
        "solution_code": '''def llamar_api_resiliente(
    ejecutor_http,
    max_intentos: int = 3,
    espera_base: float = 0.5,
    dormir=None,
) -> dict:
    """Ejecuta una llamada HTTP con backoff exponencial en errores 429/5xx."""
    esperar = dormir if dormir is not None else (lambda _s: None)
    ultimo_status = 0

    for intento in range(max_intentos):
        status, payload = ejecutor_http()
        ultimo_status = status
        if status == 200:
            return payload
        if status == 429 or status >= 500:
            if intento < max_intentos - 1:
                esperar(espera_base * (2 ** intento))
                continue
        else:
            raise RuntimeError(f"Error HTTP {status}")

    raise RuntimeError(f"Agotados los intentos. Último HTTP {ultimo_status}")
''',
        "fallback_hints": [
            "Recorre `for intento in range(max_intentos):` y desempaca `status, payload = ejecutor_http()`.",
            "Si `status == 200`, retorna `payload`. Si `status == 429 or status >= 500`, duerme solo si `intento < max_intentos - 1`.",
            "Para cualquier otro código (como 401 o 404), lanza `RuntimeError` inmediatamente fuera del reintento."
        ],
        "tests": [
            {
                "name": "Recuperación con backoff exponencial (429 -> 503 -> 200)",
                "description": "Debe esperar 0.5s y luego 1.0s antes de tener éxito.",
                "code": """resp = iter([(429, {}), (503, {}), (200, {"texto": "hola"})])
esperas = []
out = llamar_api_resiliente(lambda: next(resp), max_intentos=3, espera_base=0.5, dormir=esperas.append)
assert out == {"texto": "hola"}
assert esperas == [0.5, 1.0], f"Esperas incorrectas: {esperas}"
"""
            },
            {
                "name": "Error 401 falla de inmediato sin reintentos",
                "description": "No debe reintentar ni dormir en errores de autenticación.",
                "code": """llamadas = {"n": 0}
def fake_401():
    llamadas["n"] += 1
    return 401, {"error": "API key inválida"}

esperas = []
try:
    llamar_api_resiliente(fake_401, max_intentos=4, dormir=esperas.append)
    assert False, "Debió lanzar RuntimeError"
except RuntimeError as e:
    assert "401" in str(e)
    assert llamadas["n"] == 1
    assert esperas == []
"""
            },
            {
                "name": "Agota reintentos ante 500 persistente",
                "description": "Debe intentar exactamente max_intentos veces.",
                "code": """llamadas = {"n": 0}
def fake_500():
    llamadas["n"] += 1
    return 500, {}

esperas = []
try:
    llamar_api_resiliente(fake_500, max_intentos=3, espera_base=1.0, dormir=esperas.append)
    assert False, "Debió lanzar RuntimeError"
except RuntimeError:
    assert llamadas["n"] == 3
    assert esperas == [1.0, 2.0]
"""
            },
        ],
    },
    {
        "id": "m4_03_asyncio_parallel",
        "module_id": "module_4",
        "order": 15,
        "title": "Programación Asíncrona con `asyncio`",
        "difficulty": "Master",
        "xp": 115,
        "estimated_minutes": 12,
        "summary": "Ejecuta múltiples consultas en paralelo usando `async/await`, `asyncio.gather` y un semáforo de concurrencia.",
        "why_ai": "Si necesitas resumir 20 documentos con Gemini uno por uno, tardas 40 segundos. Con `asyncio.gather` y `asyncio.Semaphore(5)` lo haces en 4 segundos sin disparar rate-limits.",
        "lesson_md": """### Concurrencia real con `asyncio`
En tareas de red (APIs, bases de datos, LLMs), el 95% del tiempo el programa solo **espera** respuesta. `asyncio` aprovecha esa espera para lanzar varias peticiones a la vez:

```python
import asyncio

async def consultar(item: str) -> str:
    await asyncio.sleep(0.05)  # Simula espera de red
    return item.upper()

async def ejecutar_todas(items: list[str]):
    return await asyncio.gather(*(consultar(x) for x in items))
```

Con `asyncio.Semaphore(limite)` controlas cuántas corrutinas corren simultáneamente (`async with sem:`).""",
        "challenge_md": """Implementa la función asíncrona `procesar_en_paralelo(items: list, worker_async, max_concurrencia: int = 3) -> list`:

1. `worker_async` es una función `async def` que recibe un elemento de `items` y retorna un resultado.
2. Usa `asyncio.Semaphore(max_concurrencia)` para asegurar que nunca haya más de `max_concurrencia` ejecuciones simultáneas de `worker_async`.
3. Ejecuta todos los elementos concurrentemente con `asyncio.gather(...)` preservando el orden original de `items`.
4. Si `max_concurrencia <= 0`, lanza `ValueError`.""",
        "starter_code": '''import asyncio


async def procesar_en_paralelo(items: list, worker_async, max_concurrencia: int = 3) -> list:
    """Procesa items concurrentemente respetando un límite de concurrencia."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    async def demo():
        async def doblar(x):
            await asyncio.sleep(0.05)
            return x * 2

        res = await procesar_en_paralelo([1, 2, 3, 4, 5], doblar, max_concurrencia=3)
        print("Resultados:", res)

    asyncio.run(demo())
''',
        "solution_code": '''import asyncio


async def procesar_en_paralelo(items: list, worker_async, max_concurrencia: int = 3) -> list:
    """Procesa items concurrentemente respetando un límite de concurrencia."""
    if max_concurrencia <= 0:
        raise ValueError("max_concurrencia debe ser mayor que 0")

    sem = asyncio.Semaphore(max_concurrencia)

    async def tarea_protegida(item):
        async with sem:
            return await worker_async(item)

    return list(await asyncio.gather(*(tarea_protegida(it) for it in items)))
''',
        "fallback_hints": [
            "Crea un semáforo `sem = asyncio.Semaphore(max_concurrencia)` dentro de `procesar_en_paralelo`.",
            "Define una corrutina auxiliar `async def tarea(item): async with sem: return await worker_async(item)`.",
            "Lanza todas en paralelo con `await asyncio.gather(*(tarea(x) for x in items))`."
        ],
        "tests": [
            {
                "name": "Paralelismo real y orden preservado",
                "description": "6 tareas de 30ms con concurrencia 3 deben tardar ~60-120ms, no 180ms+.",
                "code": """import asyncio, time

async def run_test():
    activas = 0
    pico = 0

    async def worker(n):
        nonlocal activas, pico
        activas += 1
        pico = max(pico, activas)
        await asyncio.sleep(0.05)
        activas -= 1
        return n * 10

    t0 = time.perf_counter()
    res = await procesar_en_paralelo([1, 2, 3, 4, 5, 6], worker, max_concurrencia=3)
    dt = time.perf_counter() - t0
    assert res == [10, 20, 30, 40, 50, 60], f"Orden incorrecto: {res}"
    assert pico <= 3, f"Se excedió max_concurrencia: pico={pico}"
    assert pico >= 2, f"No corrió en paralelo: pico={pico}"
    assert dt < 0.28, f"Demasiado lento ({dt:.2f}s), parece secuencial"

asyncio.run(run_test())
"""
            },
            {
                "name": "Lista vacía y concurrencia inválida",
                "description": "Lista vacía retorna [] y concurrencia <= 0 lanza ValueError.",
                "code": """import asyncio
async def noop(x):
    return x

assert asyncio.run(procesar_en_paralelo([], noop, max_concurrencia=2)) == []
try:
    asyncio.run(procesar_en_paralelo([1], noop, max_concurrencia=0))
    assert False, "Debió lanzar ValueError"
except ValueError:
    pass
"""
            },
        ],
    },
    {
        "id": "m4_04_eval_metrics",
        "module_id": "module_4",
        "order": 16,
        "title": "Evaluación & Métricas de Calidad (Testing para IA)",
        "difficulty": "Avanzado",
        "xp": 100,
        "estimated_minutes": 10,
        "summary": "Implementa métricas estándar de evaluación (`accuracy`, `precision`, `recall`, `f1`) manejando divisiones por cero.",
        "why_ai": "Un verdadero ingeniero de IA no adivina si un prompt o modelo mejoró: lo mide con evals reproducibles y métricas como Precision, Recall y F1-Score.",
        "lesson_md": """### Lo que no se mide, no se mejora
Al evaluar un clasificador binario (ej. detectar spam o intenciones):
- **TP** (*True Positives*): real=1 y pred=1
- **FP** (*False Positives*): real=0 y pred=1
- **FN** (*False Negatives*): real=1 y pred=0
- **TN** (*True Negatives*): real=0 y pred=0

Fórmulas clave:
- `accuracy = (TP + TN) / total`
- `precision = TP / (TP + FP)` (0.0 si el denominador es 0)
- `recall = TP / (TP + FN)` (0.0 si el denominador es 0)
- `f1 = 2 * precision * recall / (precision + recall)` (0.0 si el denominador es 0)""",
        "challenge_md": """Implementa `calcular_metricas(reales: list[int], predichos: list[int]) -> dict[str, float]`:

1. Si las listas tienen distinta longitud o están vacías, lanza `ValueError`.
2. Calcula `accuracy`, `precision`, `recall` y `f1` considerando `1` como clase positiva y `0` como negativa.
3. Maneja de forma segura cualquier división por cero devolviendo `0.0` para esa métrica.
4. Redondea cada métrica a **4 decimales** (`round(..., 4)`).""",
        "starter_code": '''def calcular_metricas(reales: list[int], predichos: list[int]) -> dict[str, float]:
    """Calcula accuracy, precision, recall y f1 redondeados a 4 decimales."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    y_true = [1, 1, 0, 1, 0, 0]
    y_pred = [1, 0, 0, 1, 1, 0]
    print(calcular_metricas(y_true, y_pred))
''',
        "solution_code": '''def calcular_metricas(reales: list[int], predichos: list[int]) -> dict[str, float]:
    """Calcula accuracy, precision, recall y f1 redondeados a 4 decimales."""
    if not reales or len(reales) != len(predichos):
        raise ValueError("Las listas deben ser no vacías y de igual longitud")

    tp = sum(1 for r, p in zip(reales, predichos) if r == 1 and p == 1)
    fp = sum(1 for r, p in zip(reales, predichos) if r == 0 and p == 1)
    fn = sum(1 for r, p in zip(reales, predichos) if r == 1 and p == 0)
    tn = sum(1 for r, p in zip(reales, predichos) if r == 0 and p == 0)

    accuracy = (tp + tn) / len(reales)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    return {
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }
''',
        "fallback_hints": [
            "Usa `zip(reales, predichos)` para contar `tp`, `fp`, `fn`, `tn` en líneas muy legibles.",
            "Protege cada división con un condicional ternario `if denominador > 0 else 0.0`.",
            "Aplica `round(..., 4)` únicamente al construir el diccionario final para no acumular errores de redondeo intermedio."
        ],
        "tests": [
            {
                "name": "Cálculo estándar de métricas",
                "description": "Verifica TP=2, FP=1, FN=1, TN=2.",
                "code": """m = calcular_metricas([1, 1, 0, 1, 0, 0], [1, 0, 0, 1, 1, 0])
assert m == {"accuracy": 0.6667, "precision": 0.6667, "recall": 0.6667, "f1": 0.6667}, f"Obtuve {m}"
"""
            },
            {
                "name": "Sin predicciones positivas (división por cero segura)",
                "description": "No debe lanzar ZeroDivisionError.",
                "code": """m = calcular_metricas([1, 0, 0, 0], [0, 0, 0, 0])
assert m == {"accuracy": 0.75, "precision": 0.0, "recall": 0.0, "f1": 0.0}, f"Obtuve {m}"
"""
            },
            {
                "name": "Entradas inválidas lanzan ValueError",
                "description": "Listas vacías o longitudes distintas.",
                "code": """for a, b in (([], []), ([1, 0], [1])):
    try:
        calcular_metricas(a, b)
        assert False, "Debió lanzar ValueError"
    except ValueError:
        pass
"""
            },
        ],
    },

    # =========================================================================
    # MÓDULO 5: PYTHON + IA CON GEMINI (OBJETIVO PRIMARIO)
    # =========================================================================
    {
        "id": "m5_01_prompt_json_parser",
        "module_id": "module_5",
        "order": 17,
        "title": "Extracción Robusta de JSON desde Respuestas de LLMs",
        "difficulty": "Python + IA",
        "xp": 115,
        "estimated_minutes": 12,
        "summary": "Crea un parser infalible que extrae JSON limpio aunque el LLM responda con bloques Markdown ```json ... ```.",
        "why_ai": "Incluso cuando pides JSON a un LLM, muchas veces responde rodeándolo con texto introductorio y bloques ```json ... ```. Este parser es indispensable en cualquier app de IA real.",
        "lesson_md": """### Domando respuestas reales de LLMs
Un LLM suele responder así:
````text
¡Claro! Aquí tienes el resultado:
```json
{"tema": "Python", "nivel": "Master"}
```
Espero que te sirva.
````
Para extraer el JSON con seguridad:
1. Primero intenta buscar un bloque cercado ```` ```json ... ``` ```` o ```` ``` ... ``` ```` con expresiones regulares (`re.search(..., re.DOTALL)`).
2. Si no existe, busca desde la primera `{` (o `[`) hasta la última `}` (o `]`).
3. Parsea con `json.loads()`.""",
        "challenge_md": """Implementa `extraer_json_llm(respuesta: str) -> dict | list`:

1. Si la respuesta contiene un bloque markdown ```` ```json ... ``` ```` (o ```` ``` ... ``` ````), extrae su contenido y parséalo con `json.loads`.
2. Si no hay bloque markdown, intenta parsear el texto limpio directamente, o extrae el primer objeto `{...}` o arreglo `[...]` balanceado/delimitado por el primer `{`/`[` y último `}`/`]`.
3. Si no se puede extraer un JSON válido, lanza `ValueError("No se encontró JSON válido en la respuesta")`.""",
        "starter_code": '''import json
import re


def extraer_json_llm(respuesta: str) -> dict | list:
    """Extrae y parsea JSON desde la respuesta textual de un LLM como Gemini."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    muestra = """Aquí tienes la salida:
```json
{"lenguaje": "Python", "listo_para_ia": true}
```
"""
    print(extraer_json_llm(muestra))
''',
        "solution_code": '''import json
import re


def extraer_json_llm(respuesta: str) -> dict | list:
    """Extrae y parsea JSON desde la respuesta textual de un LLM como Gemini."""
    texto = respuesta.strip()
    if not texto:
        raise ValueError("No se encontró JSON válido en la respuesta")

    # 1. Buscar bloque markdown ```json ... ``` o ``` ... ```
    bloque = re.search(r"```(?:json)?\\s*([\\s\\S]*?)```", texto, re.IGNORECASE)
    if bloque:
        try:
            return json.loads(bloque.group(1).strip())
        except json.JSONDecodeError:
            pass

    # 2. Intentar parsear directamente
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        pass

    # 3. Buscar delimitadores externos { ... } o [ ... ]
    inicio_obj = texto.find("{")
    inicio_arr = texto.find("[")
    candidatos = [i for i in (inicio_obj, inicio_arr) if i != -1]
    if candidatos:
        inicio = min(candidatos)
        cierre = texto.rfind("}") if texto[inicio] == "{" else texto.rfind("]")
        if cierre > inicio:
            try:
                return json.loads(texto[inicio : cierre + 1])
            except json.JSONDecodeError:
                pass

    raise ValueError("No se encontró JSON válido en la respuesta")
''',
        "fallback_hints": [
            "Usa `re.search(r'```(?:json)?\\s*([\\s\\S]*?)```', texto, re.IGNORECASE)` para capturar bloques Markdown.",
            "Si no hay bloque Markdown, intenta `json.loads(texto)` directamente.",
            "Como último recurso, localiza el primer `{` o `[` con `.find()` y su cierre con `.rfind()` e intenta `json.loads` sobre ese recorte."
        ],
        "tests": [
            {
                "name": "Extrae desde bloque ```json ... ``` con texto alrededor",
                "description": "Debe ignorar saludos antes y después del bloque.",
                "code": """raw = '¡Listo!\\n```json\\n{"ok": true, "score": 9}\\n```\\nSaludos.'
assert extraer_json_llm(raw) == {"ok": True, "score": 9}
"""
            },
            {
                "name": "Extrae JSON embebido sin backticks",
                "description": "Soporta tanto objetos {} como listas [].",
                "code": """assert extraer_json_llm('Resultado: [1, 2, 3] fin') == [1, 2, 3]
assert extraer_json_llm('{"a": 1}') == {"a": 1}
"""
            },
            {
                "name": "Texto sin JSON lanza ValueError",
                "description": "No debe explotar con errores inesperados.",
                "code": """try:
    extraer_json_llm("Lo siento, no entendí tu pregunta.")
    assert False, "Debió lanzar ValueError"
except ValueError:
    pass
"""
            },
        ],
    },
    {
        "id": "m5_02_cosine_similarity",
        "module_id": "module_5",
        "order": 18,
        "title": "Similitud Coseno y Embeddings desde Cero",
        "difficulty": "Python + IA",
        "xp": 120,
        "estimated_minutes": 12,
        "summary": "Implementa la matemática central de la búsqueda semántica y las bases de datos vectoriales en Python puro.",
        "why_ai": "Cuando Gemini convierte textos en embeddings (vectores numéricos), la **similitud coseno** es exactamente cómo Pinecone, Chroma, FAISS o tu propio buscador encuentran los textos más relacionados por significado.",
        "lesson_md": """### El corazón matemático de la IA moderna
Un **embedding** es una lista de números flotantes que representa el significado de un texto. Para medir qué tan parecidos son dos vectores `a` y `b`, usamos la **Similitud Coseno**:

```
cos(a, b) = (a · b) / (||a|| * ||b||)
```

- **Producto punto**: `sum(x * y for x, y in zip(a, b))`
- **Norma (magnitud)**: `math.sqrt(sum(x * x for x in a))`
- Resultado cercano a `1.0` = significados casi idénticos; `0.0` = sin relación.""",
        "challenge_md": """Implementa dos funciones:

1. `similitud_coseno(v1: list[float], v2: list[float]) -> float`:
   - Si las longitudes difieren o están vacíos, lanza `ValueError`.
   - Si alguna norma es `0`, retorna `0.0`.
   - Retorna el coseno redondeado a **4 decimales**.
2. `buscar_mas_similares(consulta: list[float], base_vectores: list[dict], top_k: int = 2) -> list[dict]`:
   - Cada elemento de `base_vectores` tiene `{"id": ..., "texto": ..., "vector": [...]}`.
   - Calcula la similitud de `consulta` contra cada elemento, ordena de mayor a menor similitud y retorna los `top_k` mejores como `[{"id": ..., "texto": ..., "similitud": ...}, ...]`.""",
        "starter_code": '''import math


def similitud_coseno(v1: list[float], v2: list[float]) -> float:
    """Calcula la similitud coseno entre dos vectores."""
    # Escribe tu solución aquí
    pass


def buscar_mas_similares(
    consulta: list[float], base_vectores: list[dict], top_k: int = 2
) -> list[dict]:
    """Retorna los top_k documentos más cercanos semánticamente."""
    # Escribe tu solución aquí
    pass


if __name__ == "__main__":
    print("Coseno idénticos:", similitud_coseno([1, 2, 3], [2, 4, 6]))
''',
        "solution_code": '''import math


def similitud_coseno(v1: list[float], v2: list[float]) -> float:
    """Calcula la similitud coseno entre dos vectores."""
    if not v1 or len(v1) != len(v2):
        raise ValueError("Los vectores deben ser no vacíos y tener la misma dimensión")
    punto = sum(a * b for a, b in zip(v1, v2))
    norma1 = math.sqrt(sum(a * a for a in v1))
    norma2 = math.sqrt(sum(b * b for b in v2))
    if norma1 == 0 or norma2 == 0:
        return 0.0
    return round(punto / (norma1 * norma2), 4)


def buscar_mas_similares(
    consulta: list[float], base_vectores: list[dict], top_k: int = 2
) -> list[dict]:
    """Retorna los top_k documentos más cercanos semánticamente."""
    puntuados = [
        {
            "id": item["id"],
            "texto": item["texto"],
            "similitud": similitud_coseno(consulta, item["vector"]),
        }
        for item in base_vectores
    ]
    puntuados.sort(key=lambda x: x["similitud"], reverse=True)
    return puntuados[:top_k]
''',
        "fallback_hints": [
            "Producto punto: `sum(a * b for a, b in zip(v1, v2))`. Norma: `math.sqrt(sum(a * a for a in v1))`.",
            "Si `norma1 == 0 or norma2 == 0`, retorna `0.0` antes de dividir.",
            "En `buscar_mas_similares`, arma la lista de resultados con `similitud_coseno`, ordénala descendente y corta con `[:top_k]`."
        ],
        "tests": [
            {
                "name": "Coseno de vectores paralelos, ortogonales y ceros",
                "description": "Vectores proporcionales = 1.0, perpendiculares = 0.0.",
                "code": """assert similitud_coseno([1, 2, 3], [2, 4, 6]) == 1.0
assert similitud_coseno([1, 0], [0, 1]) == 0.0
assert similitud_coseno([0, 0], [1, 2]) == 0.0
"""
            },
            {
                "name": "Ranking semántico Top-K",
                "description": "Debe devolver los documentos ordenados por mayor similitud.",
                "code": """base = [
    {"id": "d1", "texto": "Receta de pasta", "vector": [0.0, 1.0, 0.0]},
    {"id": "d2", "texto": "Python y Gemini IA", "vector": [0.95, 0.1, 0.3]},
    {"id": "d3", "texto": "Tutorial Python", "vector": [0.8, 0.2, 0.1]},
]
res = buscar_mas_similares([1.0, 0.0, 0.3], base, top_k=2)
assert len(res) == 2
assert res[0]["id"] == "d2"
assert res[1]["id"] == "d3"
assert res[0]["similitud"] > res[1]["similitud"]
"""
            },
        ],
    },
    {
        "id": "m5_03_mini_rag",
        "module_id": "module_5",
        "order": 19,
        "title": "Motor Mini-RAG Completo en Python Puro",
        "difficulty": "Python + IA",
        "xp": 135,
        "estimated_minutes": 15,
        "summary": "Construye un sistema RAG (Retrieval-Augmented Generation) completo: indexa documentos, recupera contexto relevante y arma el prompt para Gemini.",
        "why_ai": "RAG es la arquitectura #1 en empresas para conectar Gemini con tus propios PDFs, bases de conocimiento y datos privados sin re-entrenar el modelo.",
        "lesson_md": """### Arquitectura RAG en 3 pasos
1. **Indexar**: almacenar documentos limpios y sus términos clave (o embeddings).
2. **Recuperar (Retrieve)**: dada una pregunta del usuario, puntuar qué documentos son más relevantes.
3. **Aumentar Prompt (Augment)**: inyectar únicamente los mejores fragmentos dentro del prompt que se enviará a Gemini, instruyéndole a responder usando **solo ese contexto**.""",
        "challenge_md": """Implementa la clase `MiniRAG`:

1. `__init__(self)`: inicializa la base de documentos vacía.
2. `indexar(self, doc_id: str, texto: str) -> None`: guarda el documento.
3. `recuperar(self, pregunta: str, top_k: int = 2) -> list[dict]`:
   - Tokeniza palabras en minúsculas alfanuméricas (`re.findall(r"\\w+", texto.lower())`) ignorando palabras de 1 o 2 letras.
   - Calcula el puntaje de cada documento como la cantidad de palabras **únicas** compartidas entre `pregunta` y el documento (`len(set_pregunta & set_doc)`).
   - Retorna hasta `top_k` documentos con `puntaje > 0`, ordenados por `puntaje` descendente, cada uno como `{"id": doc_id, "texto": texto, "puntaje": puntaje}`.
4. `construir_prompt_rag(self, pregunta: str, top_k: int = 2) -> str`:
   - Recupera los fragmentos relevantes.
   - Si no hay ninguno, retorna `"SIN_CONTEXTO"`.
   - Si hay contexto, retorna un prompt que contenga `"CONTEXTO:"`, cada documento en formato `"[doc_id] texto"` y al final `"PREGUNTA: " + pregunta`.""",
        "starter_code": '''import re


class MiniRAG:
    """Motor Retrieval-Augmented Generation en Python puro listo para Gemini."""

    def __init__(self):
        # Escribe tu solución aquí
        pass


if __name__ == "__main__":
    rag = MiniRAG()
    rag.indexar("doc1", "Python usa decoradores para extender funciones de forma limpia.")
    rag.indexar("doc2", "Gemini API permite generar JSON estructurado y llamar herramientas.")
    print(rag.construir_prompt_rag("¿Cómo genera JSON Gemini?"))
''',
        "solution_code": '''import re


class MiniRAG:
    """Motor Retrieval-Augmented Generation en Python puro listo para Gemini."""

    def __init__(self):
        self._docs: list[dict[str, str]] = []

    @staticmethod
    def _tokens(texto: str) -> set[str]:
        return {w for w in re.findall(r"\\w+", texto.lower()) if len(w) > 2}

    def indexar(self, doc_id: str, texto: str) -> None:
        self._docs.append({"id": doc_id, "texto": texto})

    def recuperar(self, pregunta: str, top_k: int = 2) -> list[dict]:
        q_tokens = self._tokens(pregunta)
        resultados = []
        for doc in self._docs:
            score = len(q_tokens & self._tokens(doc["texto"]))
            if score > 0:
                resultados.append(
                    {"id": doc["id"], "texto": doc["texto"], "puntaje": score}
                )
        resultados.sort(key=lambda r: r["puntaje"], reverse=True)
        return resultados[:top_k]

    def construir_prompt_rag(self, pregunta: str, top_k: int = 2) -> str:
        relevantes = self.recuperar(pregunta, top_k=top_k)
        if not relevantes:
            return "SIN_CONTEXTO"
        bloque = "\\n".join(f"[{r['id']}] {r['texto']}" for r in relevantes)
        return (
            "Responde usando únicamente el siguiente contexto.\\n"
            f"CONTEXTO:\\n{bloque}\\n"
            f"PREGUNTA: {pregunta}"
        )
''',
        "fallback_hints": [
            "Crea un método auxiliar `_tokens(texto)` que devuelva `{w for w in re.findall(r'\\w+', texto.lower()) if len(w) > 2}`.",
            "Usa la intersección de conjuntos `len(q_tokens & doc_tokens)` para calcular el puntaje de relevancia.",
            "En `construir_prompt_rag`, si `recuperar` devuelve lista vacía retorna `'SIN_CONTEXTO'`; si no, incluye `'CONTEXTO:'`, las líneas `[id] texto` y `'PREGUNTA: ' + pregunta`."
        ],
        "tests": [
            {
                "name": "Recuperación ordenada por relevancia",
                "description": "Debe seleccionar primero el documento con más coincidencias.",
                "code": """rag = MiniRAG()
rag.indexar("a", "Receta de café colombiano artesanal")
rag.indexar("b", "Gemini funciona con Python para crear agentes inteligentes")
rag.indexar("c", "Python es un lenguaje versátil")
res = rag.recuperar("¿Cómo crear agentes con Python y Gemini?", top_k=2)
assert len(res) == 2
assert res[0]["id"] == "b"
assert res[1]["id"] == "c"
assert res[0]["puntaje"] > res[1]["puntaje"]
"""
            },
            {
                "name": "Construcción del prompt aumentado y sin contexto",
                "description": "Incluye citas [id] y retorna SIN_CONTEXTO si nada coincide.",
                "code": """rag = MiniRAG()
rag.indexar("manual", "El límite gratuito de peticiones es 15 por minuto.")
prompt = rag.construir_prompt_rag("¿Cuál es el límite por minuto?")
assert "CONTEXTO:" in prompt
assert "[manual]" in prompt
assert "PREGUNTA: ¿Cuál es el límite por minuto?" in prompt
assert rag.construir_prompt_rag("astronomia cuantica") == "SIN_CONTEXTO"
"""
            },
        ],
    },
    {
        "id": "m5_04_ai_agent_loop",
        "module_id": "module_5",
        "order": 20,
        "title": "Reto Final Master: Loop de un Agente IA con Herramientas",
        "difficulty": "Master + IA",
        "xp": 180,
        "estimated_minutes": 18,
        "summary": "Construye el motor ReAct (Razona → Usa Herramienta → Observa → Responde) que impulsa a los agentes autónomos de IA.",
        "why_ai": "¡Esta es la cúspide de Python + IA! Así funcionan los agentes modernos con Gemini Function Calling: un bucle controlado que decide cuándo ejecutar código Python real y cuándo entregar la respuesta final.",
        "lesson_md": """### El ciclo de vida de un Agente Autónomo (ReAct)
Un agente conecta un **LLM (cerebro)** con **Herramientas Python (manos)** dentro de un bucle seguro con límite de pasos:

```
Usuario ──▶ LLM decide:
   ├─ {"tipo": "tool", "nombre": "calcular", "args": {...}}
   │       └─▶ Python ejecuta la tool ──▶ añade observación al historial ──▶ repite
   └─ {"tipo": "final", "respuesta": "..."}
           └─▶ ¡Termina y devuelve la respuesta al usuario!
```
Limitar `max_pasos` evita bucles infinitos y costos descontrolados.""",
        "challenge_md": """Implementa la clase `AgentePython`:

1. `__init__(self, cerebro_llm, herramientas: dict[str, callable], max_pasos: int = 5)`:
   - `cerebro_llm(historial: list[dict]) -> dict` simula (o envuelve) la llamada a Gemini y retorna un diccionario con:
     - `{"tipo": "tool", "nombre": str, "args": dict}` ó
     - `{"tipo": "final", "respuesta": str}`
2. `ejecutar(self, objetivo: str) -> dict`:
   - Inicia `historial = [{"rol": "user", "contenido": objetivo}]` y `pasos_usados = []`.
   - Itera hasta `max_pasos` veces llamando `decision = self.cerebro_llm(historial)`:
     - Si `decision["tipo"] == "final"`: retorna `{"exito": True, "respuesta": decision["respuesta"], "herramientas_usadas": pasos_usados}`.
     - Si `decision["tipo"] == "tool"`:
       - Busca la herramienta `nombre = decision["nombre"]`.
       - Si existe, ejecuta `resultado = herramientas[nombre](**decision.get("args", {}))` y agrega `nombre` a `pasos_usados`. Si no existe, `resultado = f"Error: herramienta '{nombre}' no encontrada"`.
       - Agrega `{"rol": "tool", "nombre": nombre, "resultado": resultado}` al `historial`.
   - Si se agotan `max_pasos` sin respuesta final, retorna `{"exito": False, "respuesta": "Límite de pasos alcanzado", "herramientas_usadas": pasos_usados}`.""",
        "starter_code": '''class AgentePython:
    """Agente autónomo con loop ReAct y ejecución de herramientas Python."""

    def __init__(self, cerebro_llm, herramientas: dict, max_pasos: int = 5):
        # Escribe tu solución aquí
        pass

    def ejecutar(self, objetivo: str) -> dict:
        # Escribe tu solución aquí
        pass


if __name__ == "__main__":
    def cerebro_demo(historial):
        if len(historial) == 1:
            return {"tipo": "tool", "nombre": "iva", "args": {"monto": 100}}
        total = historial[-1]["resultado"]
        return {"tipo": "final", "respuesta": f"El total con IVA es {total}"}

    agente = AgentePython(cerebro_demo, {"iva": lambda monto: round(monto * 1.19, 2)})
    print(agente.ejecutar("Calcula el IVA de 100"))
''',
        "solution_code": '''class AgentePython:
    """Agente autónomo con loop ReAct y ejecución de herramientas Python."""

    def __init__(self, cerebro_llm, herramientas: dict, max_pasos: int = 5):
        self.cerebro_llm = cerebro_llm
        self.herramientas = dict(herramientas)
        self.max_pasos = max_pasos

    def ejecutar(self, objetivo: str) -> dict:
        historial = [{"rol": "user", "contenido": objetivo}]
        pasos_usados: list[str] = []

        for _ in range(self.max_pasos):
            decision = self.cerebro_llm(historial)
            if decision.get("tipo") == "final":
                return {
                    "exito": True,
                    "respuesta": decision["respuesta"],
                    "herramientas_usadas": pasos_usados,
                }
            if decision.get("tipo") == "tool":
                nombre = decision["nombre"]
                args = decision.get("args", {})
                if nombre in self.herramientas:
                    resultado = self.herramientas[nombre](**args)
                    pasos_usados.append(nombre)
                else:
                    resultado = f"Error: herramienta '{nombre}' no encontrada"
                historial.append(
                    {"rol": "tool", "nombre": nombre, "resultado": resultado}
                )

        return {
            "exito": False,
            "respuesta": "Límite de pasos alcanzado",
            "herramientas_usadas": pasos_usados,
        }
''',
        "fallback_hints": [
            "Inicializa `historial = [{'rol': 'user', 'contenido': objetivo}]` y `pasos_usados = []`, luego haz `for _ in range(self.max_pasos):`.",
            "Llama a `decision = self.cerebro_llm(historial)`. Si `decision['tipo'] == 'final'`, retorna inmediatamente el diccionario con `exito: True`.",
            "Si `decision['tipo'] == 'tool'`, verifica si `nombre in self.herramientas`, ejecuta con `**args`, añade el resultado al `historial` y sigue el bucle."
        ],
        "tests": [
            {
                "name": "Agente encadena 2 herramientas y entrega respuesta final",
                "description": "Debe pasar las observaciones en historial y registrar herramientas usadas.",
                "code": """def cerebro(hist):
    if len(hist) == 1:
        return {"tipo": "tool", "nombre": "doblar", "args": {"x": 21}}
    if len(hist) == 2:
        val = hist[-1]["resultado"]
        return {"tipo": "tool", "nombre": "formatear", "args": {"valor": val}}
    return {"tipo": "final", "respuesta": f"Listo: {hist[-1]['resultado']}"}

tools = {
    "doblar": lambda x: x * 2,
    "formatear": lambda valor: f"USD ${valor}",
}
agente = AgentePython(cerebro, tools, max_pasos=5)
out = agente.ejecutar("Dobla 21 y ponle moneda")
assert out == {
    "exito": True,
    "respuesta": "Listo: USD $42",
    "herramientas_usadas": ["doblar", "formatear"],
}, f"Obtuve {out}"
"""
            },
            {
                "name": "Maneja herramienta desconocida sin caerse",
                "description": "Reporta el error al historial para que el LLM pueda recuperarse.",
                "code": """def cerebro_recupera(hist):
    if len(hist) == 1:
        return {"tipo": "tool", "nombre": "fantasma", "args": {}}
    assert "no encontrada" in hist[-1]["resultado"]
    return {"tipo": "final", "respuesta": "Me recuperé del error"}

agente = AgentePython(cerebro_recupera, {})
out = agente.ejecutar("Prueba")
assert out["exito"] is True
assert out["herramientas_usadas"] == []
"""
            },
            {
                "name": "Protección contra bucle infinito (max_pasos)",
                "description": "Detiene la ejecución al alcanzar max_pasos.",
                "code": """def cerebro_infinito(hist):
    return {"tipo": "tool", "nombre": "ping", "args": {}}

agente = AgentePython(cerebro_infinito, {"ping": lambda: "pong"}, max_pasos=3)
out = agente.ejecutar("Loop")
assert out["exito"] is False
assert len(out["herramientas_usadas"]) == 3
"""
            },
        ],
    },
]

# Plantillas ejecutables en vivo para el Laboratorio Python + Gemini
AI_LAB_TEMPLATES: list[dict[str, str]] = [
    {
        "id": "lab_hello_gemini",
        "title": "1. Tu Primera Llamada a Gemini en Python",
        "badge": "Inicio Rápido",
        "description": "Conéctate a Gemini usando Python puro con tu API Key ya configurada en el entorno.",
        "code": '''import os
from pymaster_ai import ask_gemini

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

respuesta = ask_gemini(
    "Dame 3 consejos ultra prácticos para pasar de Python intermedio "
    "a construir aplicaciones con IA. Responde en viñetas cortas.",
    temperature=0.6,
)
print(f"🤖 Respuesta de {MODEL}:\\n")
print(respuesta)
''',
    },
    {
        "id": "lab_structured_json",
        "title": "2. Salidas Estructuradas (JSON + Pydantic)",
        "badge": "Producción",
        "description": "Fuerza a Gemini a responder JSON estricto y valídalo automáticamente con Pydantic.",
        "code": '''import json
from pydantic import BaseModel, Field
from pymaster_ai import ask_gemini


class PlanEstudio(BaseModel):
    tema: str
    nivel: str
    ejercicios_sugeridos: list[str] = Field(min_length=2)
    proyecto_mini: str


prompt = """
Devuelve ÚNICAMENTE un JSON válido con esta estructura exacta:
{
  "tema": "Decoradores y Async en Python",
  "nivel": "Avanzado",
  "ejercicios_sugeridos": ["ejercicio 1", "ejercicio 2", "ejercicio 3"],
  "proyecto_mini": "idea concreta de proyecto con IA"
}
"""

raw = ask_gemini(prompt, json_mode=True)
plan = PlanEstudio.model_validate_json(raw)
print("✅ JSON validado con Pydantic:\\n")
print(json.dumps(plan.model_dump(), indent=2, ensure_ascii=False))
''',
    },
    {
        "id": "lab_mini_rag",
        "title": "3. Mini-RAG Real con Tus Propios Textos",
        "badge": "RAG",
        "description": "Combina recuperación en Python con generación fundamentada en Gemini.",
        "code": '''import re
from pymaster_ai import ask_gemini

DOCUMENTOS = {
    "politica_remoto": "El equipo trabaja 100% remoto los lunes, miércoles y viernes. Martes y jueves son opcionales.",
    "stack_tecnico": "Usamos Python 3.14, SQLite, Pydantic y la API de Gemini para automatización inteligente.",
    "presupuesto_ia": "Cada proyecto piloto cuenta con un presupuesto de 200 USD mensuales para APIs de IA.",
}

def recuperar(pregunta: str) -> str:
    palabras = {w for w in re.findall(r"\\w+", pregunta.lower()) if len(w) > 2}
    ranking = sorted(
        DOCUMENTOS.items(),
        key=lambda kv: len(palabras & set(re.findall(r"\\w+", kv[1].lower()))),
        reverse=True,
    )
    top_id, top_txt = ranking[0]
    return f"[{top_id}] {top_txt}"

pregunta = "¿Qué tecnologías usa el equipo para automatización?"
contexto = recuperar(pregunta)
print("🔎 Contexto recuperado:", contexto, "\\n")

respuesta = ask_gemini(
    f"Responde SOLO usando este contexto y cita el identificador:\\n{contexto}\\n\\nPregunta: {pregunta}"
)
print("🤖 Respuesta RAG de Gemini:\\n", respuesta)
''',
    },
    {
        "id": "lab_mini_agent",
        "title": "4. Agente IA con Herramientas Python en Vivo",
        "badge": "Agentes IA",
        "description": "Dale herramientas Python reales a Gemini y mira cómo decide cuál ejecutar.",
        "code": '''import json
import math
from pymaster_ai import ask_gemini

HERRAMIENTAS = {
    "calcular_hipotenusa": lambda a, b: round(math.hypot(a, b), 2),
    "convertir_usd_a_cop": lambda usd: round(usd * 4100, 2),
}

consulta = "¿Cuánto son 35 dólares en pesos colombianos?"
prompt_agente = f"""
Tienes estas herramientas disponibles:
- calcular_hipotenusa(a: float, b: float)
- convertir_usd_a_cop(usd: float)

Pregunta del usuario: "{consulta}"

Responde SOLO JSON con el formato:
{{"tool": "nombre_herramienta", "args": {{"param": valor}}}}
"""

decision = json.loads(ask_gemini(prompt_agente, json_mode=True))
print("🧠 Decisión de Gemini:", decision)

nombre_tool = decision["tool"]
resultado = HERRAMIENTAS[nombre_tool](**decision["args"])
print(f"🛠️ Resultado ejecutado en Python ({nombre_tool}): {resultado}")

respuesta_final = ask_gemini(
    f"El usuario preguntó: '{consulta}'. La herramienta '{nombre_tool}' devolvió {resultado}. "
    "Redacta una respuesta amable y clara en 1 frase."
)
print("🤖 Respuesta Final:", respuesta_final)
''',
    },
]


def get_exercise_by_id(exercise_id: str) -> dict[str, Any] | None:
    for ex in EXERCISES:
        if ex["id"] == exercise_id:
            return ex
    return None


def get_module_exercise_map() -> dict[str, list[str]]:
    mapping: dict[str, list[str]] = {m["id"]: [] for m in MODULES}
    for ex in EXERCISES:
        mapping.setdefault(ex["module_id"], []).append(ex["id"])
    return mapping
