# Introduction

**CloudBerry** is a modular, object-oriented Python backend framework built on top of **Flask**.

## Why CloudBerry?

Flask is lightweight and flexible, but larger applications often need a clear structure for organizing routes, business logic, and shared services. CloudBerry brings a structured, NestJS-inspired architecture to Python while delegating HTTP parsing, WSGI, and routing mechanics to Flask and Werkzeug.

## Core Principles

- **Object-Oriented First:** Endpoints live inside `Controller` classes, business logic lives inside `Service` classes, and features are grouped into `Module` classes.
- **Explicit Dependencies:** Services are injected into controllers through constructor arguments (`__init__`).
- **Module Encapsulation:** Modules only share providers that they explicitly list in `exports`.
- **Centralized Error Handling:** Framework and HTTP exceptions produce consistent JSON responses without leaking internal stack traces in production.
- **Flask Under the Hood:** CloudBerry uses Flask as its HTTP and WSGI engine, so you can deploy with any standard WSGI server such as Gunicorn or Waitress.
