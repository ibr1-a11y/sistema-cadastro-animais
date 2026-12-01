import flet as ft

from controllers.animal_controller import AnimalController
from models.animal_model import AnimalModel
from views.animal_view import AnimalView


def main(page: ft.Page) -> None:
    """Inicializa as camadas Model, Controller e View da aplicação."""
    model = AnimalModel()
    controller = AnimalController(model)
    AnimalView(page, controller)


if __name__ == "__main__":
    ft.run(main)
