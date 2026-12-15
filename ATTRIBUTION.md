# Atribución y licencias

Stride usa datos e imágenes de terceros. Esta página reúne los créditos y las condiciones que deben mantenerse visibles en la demo y en la documentación.

## 1. Catálogo: StockX a través de Packet

- **Fuente del catálogo:** [StockX](https://stockx.com/)
- **API:** [Packet](https://pckt.sh/) (`https://api.pckt.sh/v1/kdb/stockx/products`)
- **Uso en Stride:** subconjunto de 12.000 productos de calzado de 16 marcas, con metadatos normalizados e imágenes redimensionadas.
- **Licencia:** no hay una licencia abierta. El catálogo se usa como **demostración de portafolio**, sin redistribución y sin afirmar afiliación.

StockX y Packet conservan todos los derechos sobre sus datos, marcas y contenidos. Stride no vende, sublicencia ni redistribuye el catálogo. El repositorio no versiona el catálogo ni las imágenes: se conservan solo en local para la demo.

> Packet marca su endpoint compatible con KicksDB como **deprecated**. Si el servicio cambia o desaparece, la demo puede migrar a otra fuente.

## 2. Imágenes

- Las imágenes de producto provienen del CDN de StockX (`images.stockx.com`).
- Stride usa una versión redimensionada a un máximo de 640 px y convertida a WebP para servirla en la demo.
- No se redistribuyen las imágenes ni se ofrece un archivo descargable del catálogo.
- Las imágenes se usan únicamente para identificar los productos en la búsqueda.
- Si un titular solicita la retirada de una imagen o un producto, se elimina de la demo.

## 3. Marcas y nombres de producto

- Nike, Adidas, Jordan, New Balance, Puma, ASICS, Vans, Converse, Reebok, Timberland, Birkenstock, Crocs, Under Armour, On, Dr. Martens, UGG y el resto de marcas pertenecen a sus respectivos propietarios.
- Stride es una demostración técnica de búsqueda visual. **No está afiliado a StockX, Packet ni a las marcas del catálogo.**
- La presencia de un producto no implica una recomendación, una oferta ni disponibilidad real.

## 4. Precios de demostración

- StockX publica precios de mercado, pero Stride **no** los usa.
- Todos los precios de la demo son **sintéticos** y se generan de forma determinista a partir del identificador del producto y su categoría.
- No representan ofertas, disponibilidad, valuación de mercado ni precios históricos.
- La UI y el README lo indican explícitamente con la etiqueta "Precio de demostración".

## 5. Tipografías e iconos (previstos)

| Recurso | Licencia | Uso |
|---|---|---|
| Fraunces | SIL Open Font License 1.1 | Títulos y precios. |
| Inter | SIL Open Font License 1.1 | Texto de interfaz. |
| Lucide | ISC | Iconos de navegación y acciones. |

Las licencias se incluirán en el repositorio cuando se incorporen los assets.

## 6. Código del proyecto

El código y la documentación originales de Stride se publican bajo licencia MIT (ver [LICENSE](LICENSE)). Esa licencia **no** cubre el catálogo, las imágenes, las marcas ni los datos de StockX o Packet.

## 7. Cómo mantener la atribución

- El footer de la aplicación incluye un enlace a esta página.
- La página `/atribucion` reproduce los créditos, el aviso de no afiliación y el disclaimer de precios.
- El README enlaza a esta página.
- La documentación de datos explica la fuente y las limitaciones de uso.
- No se publica un archivo con el catálogo completo ni un mirror de las imágenes.

## 8. Contacto

Para correcciones de atribución o solicitudes de retirada, abre un issue en el repositorio.
