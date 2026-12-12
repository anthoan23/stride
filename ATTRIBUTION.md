# Atribución y licencias

Stride usa datos e imágenes de terceros. Esta página reúne los créditos y las condiciones que deben mantenerse visibles en la demo y en la documentación.

## 1. Dataset: Amazon Berkeley Objects (ABO)

- **Fuente:** [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)
- **Titular:** Amazon.com
- **Licencia:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Uso en Stride:** subconjunto de calzado (`SHOES`, `BOOT`, `SANDAL`, `TECHNICAL_SPORT_SHOE`) con título en inglés e imagen principal.

### Crédito requerido

> Credit for the data, including all images and 3D models, must be given to: **Amazon.com**
>
> Credit for building the dataset, archives and benchmark sets must be given to:
> Matthieu Guillaumin (Amazon.com), Thomas Dideriksen (Amazon.com), Kenan Deng (Amazon.com), Himanshu Arora (Amazon.com), Xi (Brian) Zhang (Amazon.com), Tomas Yago-Vicente (Amazon.com), Jasmine Collins (UC Berkeley), Shubham Goel (UC Berkeley) and Jitendra Malik (UC Berkeley).

### Cita académica

Si se usa ABO en una publicación, los autores piden citar:

```bibtex
@article{collins2022abo,
  title={ABO: Dataset and Benchmarks for Real-World 3D Object Understanding},
  author={Collins, Jasmine and Goel, Shubham and Deng, Kenan and Luthra, Achleshwar and
          Xu, Leon and Gundogdu, Erhan and Zhang, Xi and Yago Vicente, Tomas F and
          Dideriksen, Thomas and Arora, Himanshu and Guillaumin, Matthieu and
          Malik, Jitendra},
  journal={CVPR},
  year={2022}
}
```

### Cambios realizados por Stride

De acuerdo con CC BY 4.0, se declaran los cambios:

- Se seleccionó un subconjunto de listings de calzado.
- Se descargaron las imágenes principales y se redimensionaron a un máximo de 640 px en el lado mayor.
- Las imágenes se convirtieron a WebP con compresión.
- Los metadatos se normalizaron (colores, categorías, género, material) y se filtraron títulos en inglés.
- Se generaron precios de demostración; **no provienen de ABO**.
- Se añadieron campos derivados para búsqueda y presentación.

## 2. Marcas y nombres de producto

- Las marcas, modelos y nombres de producto mostrados pertenecen a sus respectivos propietarios.
- Stride es una demostración de búsqueda y no está afiliado a Amazon ni a las marcas del catálogo.
- La presencia de un producto no implica una recomendación ni una oferta real.

## 3. Precios de demostración

- ABO no incluye precios.
- Todos los precios mostrados en Stride son **sintéticos**, generados de forma determinista para la demo.
- No representan ofertas, disponibilidad ni valores de mercado.
- La UI y el README lo indican explícitamente.

## 4. Tipografías e iconos (previstos)

| Recurso | Licencia | Uso |
|---|---|---|
| Fraunces | SIL Open Font License 1.1 | Títulos y precios. |
| Inter | SIL Open Font License 1.1 | Texto de interfaz. |
| Lucide | ISC | Iconos de navegación y acciones. |

Las licencias se incluirán en el repositorio cuando se incorporen los assets.

## 5. Código del proyecto

El código y la documentación originales de Stride se publican bajo licencia MIT (ver [LICENSE](LICENSE)). Esa licencia **no** cubre el dataset, las imágenes ni las marcas de terceros.

## 6. Cómo mantener la atribución

- El footer de la aplicación incluye un enlace a esta página.
- La página `/atribucion` reproduce el crédito y el enlace a CC BY 4.0.
- El README enlaza a esta página.
- Si se redistribuyen imágenes, se mantiene el crédito y se indican los cambios.

## 7. Contacto

Para correcciones de atribución o retirada de contenido, abre un issue en el repositorio.
