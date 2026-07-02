from flask import Flask

from bootstrap.app_factory import create_app as build_app


def create_app(config: dict | None = None, *, seed_data: bool | None = None) -> Flask:
    return build_app(config=config, seed_data=seed_data)
