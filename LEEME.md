# Simulador de Conducción

## Probar el juego
El juego carga los modelos y texturas por red, así que no se abre con doble clic: necesita un servidor local.

    python -m http.server 8000

Luego abre http://localhost:8000 en el navegador.


## Ajustes de esta versión
- Disparo: dirección de dispersión estabilizada y comprobación de impactos contra la geometría real de los vehículos para evitar tiros que se desvíen o fallen por cajas aproximadas.
- CJ: se conservan los clips originales de caminar/correr del paquete de animaciones y se añade una animación de agacharse y recoger armas, además de una transición al equiparlas.
- Sonido: perfiles de motor diferenciados para Lexus, Skyline, Raptor, mototaxi y bicimoto; se suavizaron los tonos de motor y se añadieron transitorios al cambiar de marcha en los coches.
- Luces: faros delanteros y pilotos traseros funcionales para la bicimoto y luces/haces para los otros coches; `H` cambia apagadas, cortas y largas en el vehículo controlado. Las luces de freno se intensifican al frenar.
- Ratón: el botón `MOSTRAR MOUSE / OCULTAR MOUSE` aparece arriba a la izquierda al iniciar. `Esc` libera el ratón y `F1` alterna el bloqueo.

## Editar
- El código está en `src/`. No edites `index.html` a mano, porque se regenera.
- Después de cada cambio ejecuta `python build.py` y recarga el navegador.

## Qué hay en cada archivo
| Archivo | Contenido |
|---|---|
| `shell.html` | Interfaz: HUD, menús, controles táctiles, carga de modelos |
| `physics.js` | Física de los carros: suspensión, llantas, choques |
| `pT.js` | Escena: luces, cielo, gasolinera, taller, tuning |
| `p14_roads.js` | Carreteras y estacionamiento |
| `p_tire.js` | Llantas realistas generadas |
| `p2_car.js` | Lexus (modelo, luces, puertas) |
| `p2_tail.js` | CJ: animaciones, ciclo de día y noche |
| `p3.js` | Controles, cámara, caminar a pie |
| `p4.js` | Bucle principal, subir y bajar del Lexus |
| `p5.js` | Minimapa, mapa grande y GPS |
| `p6.js` | Bicimoto |
| `p7.js` | Mototaxi (desactivada) |
| `p8.js` | Skyline y Raptor, lanzarse del carro, incendios |
| `p9.js` | Dinero, gasolina, poses |
| `p10.js` | Tienda de tuning |
| `p12_arms.js` | Armas, disparos, agujeros de bala, vidrios, llantas ponchadas |
| `p13_fps.js` | Vista en primera persona con armas |

Los archivos `.js` de la carpeta principal (`car.js`, `r34.js`, `raptor.js`, `chr.js`, etc.) son los modelos 3D empaquetados, y `tex/` tiene las texturas.

## Ajustes adicionales de conducción y cámara
- Conducción: el coche responde antes al volante y al acelerador; el cambio automático ya no se queda atascado en primera por el control de tracción.
- Retención: al soltar W, el motor retiene y el coche reduce velocidad progresivamente; S frena sin engranar reversa por accidente. Para retroceder, activa caja manual con T y selecciona R con Q.
- Frenos y dirección: se reforzaron frenos y respuesta del volante en Lexus, Skyline y Raptor.
- Primera persona: se redujo el tamaño de los brazos y la pistola, se mejoró la iluminación de la mano y se mantuvo el disparo alineado con el centro de la cámara.
- Resolución: abre «Ajustes de pantalla» desde el menú inicial o desde pausa. La selección se guarda en el navegador; «Automática» conserva la adaptación dinámica.

## Ajustes de esta versión (V3)
- Al disparar, CJ orienta el cuerpo hacia la dirección real de la cámara incluso sin mantener el apuntado.
- El apuntado admite mayor elevación vertical; el arma en primera persona acompaña la inclinación de la cámara.
- En primera persona dentro del Skyline y la Raptor se oculta el modelo del conductor para evitar que el cuello atraviese la cámara.
- Los volantes del Lexus, Skyline y Raptor tienen giro suavizado; las manos del conductor siguen los agarres del volante.


## V4 — carretera y cámara más inmersivas
- Lexus: se inicializó correctamente el ángulo del volante y ahora gira con suavidad; se añadieron manos y antebrazos del conductor siguiendo el aro.
- Skyline y Raptor: se muestran manos y antebrazos en primera persona, enlazados a los puntos de agarre y al giro del volante.
- Carretera: textura de asfalto con árido, parches, bandas de rodadura y microfisuras; hombros de grava y bandas oscuras de desgaste.
- Campo: textura de hierba más variada y matas 3D instanciadas en los márgenes, agrupadas por sectores para limitar el coste de renderizado.
- Primera persona: movimiento de cabeza y respiración al caminar, balanceo lateral y desplazamiento suave por fuerzas G, vibración sutil según velocidad y superficie.


## V4.3 - corrección definitiva de InstancedMesh
- Se sobrescribe computeBoundingSphere de forma incondicional en Three.js r128.
- Cada instancia recibe además el método directamente al crearse.
- Se desactiva frustumCulled en los InstancedMesh del proyecto para no activar el camino incompatible de culling de r128.
- Se añade un identificador de versión y cache-busting al script de Three.js.
- Extraer en una carpeta nueva y recargar con Ctrl+Shift+R.


## V4.4 - reparación del error computeBoundingSphere
- La V4.3 copiaba el método desde el prototipo; si esa propiedad no existía en la instancia cargada, se copiaba `undefined`.
- La V4.4 instala el método seguro en el prototipo y lo asigna directamente a cada instancia al construirse mediante un Proxy del constructor.
- Cada InstancedMesh fuerza `frustumCulled=false`, evitando el recorrido de recorte que causaba el fallo en Three.js r128.
- Se eliminaron las asignaciones indirectas antiguas desde los módulos de carretera y objetos.
- Se añadió una marca de versión nueva al CDN y metadatos para impedir la caché de la página.
- Extraer en una carpeta nueva y abrir `http://localhost:8000/?v=44`; no reutilizar la pestaña antigua.


## Interacción trasera del Lexus
- Al acercarte y pulsar `F`, CJ se desplaza a la parte trasera del Lexus y queda colgado del borde, con la cámara siguiendo al coche desde atrás y ligeramente elevada.
- `Espacio` inicia la animación para subir al asiento del conductor; `S` suelta al personaje y lo deja caer al suelo.
- Durante el agarre, la cámara se acerca y encuadra la parte trasera del coche y al personaje. Al terminar de subir, el Lexus conserva una cámara trasera centrada y cercana (en lugar de volver a la cámara lejana). La tecla `V` sigue permitiendo cambiar de cámara.
