"""Servicio de suma: lógica pura, reutilizable sin Flask."""

from numbers import Real


class Sumar:
    """Suma dos números que se asignan como atributos al crear la instancia."""

    def __init__(self, a: Real, b: Real) -> None:
      
      
        self.a = a
        self.b = b

    def sumar(self) -> Real:
        for nombre, valor in (("a", self.a), ("b", self.b)):
                if isinstance(valor, bool) or not isinstance(valor, Real):
                    raise TypeError(
                        f"'{nombre}' debe ser un número, se recibió: {type(valor).__name__}"
                    )
        return self.a + self.b
