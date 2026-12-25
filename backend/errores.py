class ErrorApi(Exception):
    """Error esperado, con un mensaje que se le puede mostrar al usuario."""

    def __init__(self, mensaje, codigo=400):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo
