# Condiciones de uso del sitio de práctica

Comprobación hecha el 17-12-2026, antes de escribir las pruebas.

| Sitio | Qué se comprobó | Conclusión |
|---|---|---|
| the-internet.herokuapp.com | El repositorio oficial del proyecto (saucelabs/the-internet) lo describe como una aplicación de ejemplo pensada para escribir pruebas de aceptación automatizadas contra ella. Licencia de código abierto. El archivo `robots.txt` no contiene restricciones. El README advierte de que el sitio lo comparten muchas ejecuciones. | **Elegido.** Automatizar unas pocas pruebas funcionales es el uso previsto. |
| saucedemo.com | No se encontraron términos propios del sitio. Los términos generales y la política de uso aceptable del proveedor prohíben el rastreo masivo y la carga no razonable, y no mencionan el sitio de demostración. | **Descartado** por falta de una autorización explícita. |

## Buenas prácticas aplicadas por respeto al sitio compartido

- Suite pequeña, alrededor de quince pruebas de interfaz, ejecutada en serie, sin paralelismo ni bucles de carga.
- Sin pruebas de rendimiento ni de estrés contra el sitio.
- En CI solo se ejecuta al publicar cambios o a mano. No hay ejecuciones programadas.
- Ninguna credencial en el código. El acceso correcto solo se prueba con credenciales recibidas por variables de entorno.

Si las condiciones del sitio cambian, se debe repetir esta comprobación antes de volver a ejecutar la suite.
