---
title: "ADR: Using A Makefile"
tags: [code, architecture]
---

# Decision

I decided to use a Makefile to streamline and automate common development tasks for the movie system application.

I find that using a Makefile, even with projects that are not written in C/C++, can significantly improve developer productivity by providing a simple and consistent interface for executing complex commands. This is especially useful for onboarding new team members, as they can quickly get up to speed with the project's workflow.

The Makefile is located at the root of the project directory and includes targets for setting up the environment, running the application, executing tests, and cleaning up build artifacts.
