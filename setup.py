from setuptools import setup, find_packages

MODERN_PACKAGES = [
    "sketion*",
    "adapters*",
    "composition*",
    "design*",
    "export*",
    "layout*",
    "render*",
    "repair*",
    "semantic*",
    "validation*",
    "visual_intelligence*",
]

LEGACY_AND_DEV_EXCLUDES = [
    "engines*",
    "rendering*",
    "architecture*",
    "templates*",
    "tests*",
    "outputs*",
    "docs*",
    "scripts*",
    "AUDITORIA_*",
]

setup(
    name="sketion",
    version="13.0.0",
    description="Autonomous Diagram Design Engine (Excalidraw, SVG, PDF, PNG, Mermaid & MCP)",
    author="Luis Rodriguez",
    url="https://github.com/luisrodriguez-rgb/Sketion-Diagram-Design-Engine-",
    packages=find_packages(include=MODERN_PACKAGES, exclude=LEGACY_AND_DEV_EXCLUDES),
    py_modules=["sketion_cli", "sketion_mcp_server"],
    entry_points={
        "console_scripts": [
            "sketion=sketion_cli:main",
            "sketion-mcp=sketion_mcp_server:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Topic :: Multimedia :: Graphics :: Presentation",
        "Topic :: Software Development :: Documentation",
    ],
)
