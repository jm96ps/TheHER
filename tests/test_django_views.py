"""Smoke tests for Django HTTP endpoints in the `her` web application."""

import os
import pytest

django = pytest.importorskip("django")


@pytest.fixture(scope="module")
def django_client():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "theher_django.settings")
    django.setup()
    from django.test import Client
    return Client()


def test_index_page_renders(django_client):
    resp = django_client.get("/")
    assert resp.status_code == 200


def test_docs_and_about_pages_render(django_client):
    assert django_client.get("/docs").status_code == 200
    assert django_client.get("/about").status_code == 200


def test_load_sample_returns_json(django_client):
    resp = django_client.get("/load_sample?sample=Pt_example.txt")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["success"] is True
    assert payload["filename"] == "Pt_example.txt"
    assert len(payload["content"]) > 0
    assert "available_samples" in payload


def test_fit_endpoint_rejects_get(django_client):
    resp = django_client.get("/fit")
    assert resp.status_code == 405
    assert resp.json()["success"] is False
