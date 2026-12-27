
import ast
import math

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.metrics import sp, dp

Window.clearcolor = (0.055, 0.065, 0.09, 1)


def calculate(expression):
    funcs = {
        "sqrt": math.sqrt,
        "sin": lambda x: math.sin(math.radians(x)),
        "cos": lambda x: math.cos(math.radians(x)),
        "tan": lambda x: math.tan(math.radians(x)),
        "log": math.log10,
        "ln": math.log
    }

    ops = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.Mod: lambda a, b: a % b,
        ast.Pow: lambda a, b: a ** b
    }

    def calc(node):
        if isinstance(node, ast.Expression):
            return calc(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            a, b = calc(node.left), calc(node.right)
            if isinstance(node.op, ast.Pow) and abs(b) > 100:
                raise ValueError()
            return ops[type(node.op)](a, b)

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            v = calc(node.operand)
            return -v if isinstance(node.op, ast.USub) else v

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name in funcs and len(node.args) == 1:
                return funcs[name](calc(node.args[0]))

        raise ValueError()

    return calc(ast.parse(expression, mode="eval"))


class CalculatorApp(App):

    def build(self):
        self.expression = ""

        root = BoxLayout(
            orientation="vertical",
            padding=dp(5),
            spacing=dp(5)
        )

        self.display = TextInput(
            text="0",
            readonly=True,
            multiline=False,
            halign="right",
            font_size=sp(42),
            size_hint_y=0.24,
            background_color=(0.10, 0.12, 0.17, 1),
            foreground_color=(1, 1, 1, 1)
        )

        root.add_widget(self.display)

        keys = [
            ["C", "DEL", "%", "/", "√"],
            ["7", "8", "9", "*", "sin"],
            ["4", "5", "6", "-", "cos"],
            ["1", "2", "3", "+", "tan"],
            ["0", ".", "(", ")", "log"],
            ["^", "x²", "ln", "=", ""]
        ]

        grid = GridLayout(
            cols=5,
            spacing=dp(5),
            size_hint_y=0.76
        )

        for row in keys:
            for key in row:
                if not key:
                    grid.add_widget(Label())
                    continue

                special = key in [
                    "sin", "cos", "tan", "log", "ln", "√", "x²"
                ]

                btn = Button(
                    text=key,
                    font_size=sp(32 if special else 30),
                    bold=True,
                    background_normal="",
                    background_color=self.button_color(key),
                    color=(1, 1, 1, 1)
                )

                btn.bind(
                    on_press=lambda instance, k=key: self.press(k)
                )

                grid.add_widget(btn)

        root.add_widget(grid)
        return root

    def button_color(self, key):
        if key == "=":
            return (0.1, 0.55, 0.95, 1)
        if key in ["C", "DEL"]:
            return (0.8, 0.2, 0.22, 1)
        if key in ["+", "-", "*", "/", "^", "%"]:
            return (0.2, 0.3, 0.48, 1)
        if key in ["sin", "cos", "tan", "log", "ln", "√", "x²"]:
            return (0.25, 0.3, 0.4, 1)
        return (0.14, 0.17, 0.23, 1)

    def press(self, key):
        if key == "C":
            self.expression = ""

        elif key == "DEL":
            self.expression = self.expression[:-1]

        elif key == "=":
            try:
                self.expression = str(calculate(self.expression))
            except Exception:
                self.expression = ""
                self.display.text = "Xatolik"
                return

        else:
            replacements = {
                "√": "sqrt(",
                "sin": "sin(",
                "cos": "cos(",
                "tan": "tan(",
                "log": "log(",
                "ln": "ln(",
                "x²": "**2",
                "^": "**"
            }
            self.expression += replacements.get(key, key)

        self.display.text = self.expression or "0"


if __name__ == "__main__":
    CalculatorApp().run()
