<img src="frontend/public/logo.svg" width="128" alt="Kata logo" />

[![Test](https://github.com/Kemphire/kata/actions/workflows/test.yml/badge.svg)](https://github.com/Kemphire/kata/actions/workflows/test.yml)
[![Release](https://github.com/Kemphire/kata/actions/workflows/release.yml/badge.svg)](https://github.com/Kemphire/kata/actions/workflows/release.yml)
[![Version](https://img.shields.io/github/v/tag/Kemphire/kata?label=version&logo=semver)](https://github.com/Kemphire/kata/releases)
[![Coverage](https://codecov.io/gh/Kemphire/kata/branch/main/graph/badge.svg)](https://codecov.io/gh/Kemphire/kata)

## Introduction

Kata: Event booking system with admin pannel and gated api routes

This porject is built in accordance with the requirements mentioned in assestment

- A FastAPI server to serve the api
- A React SPA dashboard for users to book and,
- For admins to create/update/delete new events

## Setup

### Backend

#### Without Docker 

- You will need `uv` to run the server locally
  - Linux/mac
    - `curl -LsSf https://astral.sh/uv/install.sh | sh`
  - Windows
    - `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"' 
- Before running the server first spin up a postgresql db
  - if you have docker installed, then just run `docker compose up -d`
  - You will have your postgresql up running
  - add the url string inside backend/.env.local
- Then from the `backend/` run
  - `uv run api`
  - your server will be up and running at port 8000

#### With Docker

- set DB_URL in .env (root)
- run `docker compose up -d`
- you will have your server up and running at `localhost:8000`


### Frontend

- in `frontend/` set VITE_API_BASE to the backend url
- Install node.js if you haven't, then run the below command
  - `npm run dev` from `frontend/` directory
- you will have your frontend up and running at `localhost:3000`

## Testing

### ON Real Site

Use the below credentials to login as `Admin User` to create new events

Email -> admin@email.com
Password -> 12345678

### Local

You simple use backend/test.http file, it contains detailed request/response payload and headers along with route and placeholders variables to get you started for api testing

You can also use that file in Postman or install a rest api client extension in your vscode to use it directly from vscode

## Architecture

### Access Control

The backend follows a pretty simple role based access control model to maintain ownership of routes, every user has a role assigned, and it can only access the routes it is meant to access nothing more or less

A route which is expected to be accessed by a user having `write` access on event cannot be accessed by user having only `read` access.

Admins have super privillages, then can access any enitities given that they own the entity.

### Core Logic

The core logic is supported by a relational database, so most of the logic revolves around relationship of the tables, i just wrote efficient and fast queries for it

I'm using JWT based authentication, every user get's a short lived access and a longed live refresh token, refresh tokens are used to get new access token when it gets expired.

I've strictly followed http semantics, proper error codes for their respective scenarios, and all errors are enriched with proper details

### Infrastructure

The FastAPI backend and production database is deployed on Railways as an on-premise serverless compute resources, for every release i've github actions which builds the docker image of server, pushes it to the github container registry, then a job deploys the container on railways

The frontend is deployed on vercel and hosted on my subdomain `incubyte.kemphire.dev`


## Tech Stack

- Python
- Postgresql
- FastAPI
- Github Actions
- Typescript
- React
- Tanstack Router
- Tanstack Query

## AI Usage

### Backend

All the interfaces and sql queries were personally written and designed by me, the wirring and boilerplate was entirely done by the agent

### Frontend

The UI is a product of my creativity but all the code implementation was done by agent, i worked as an orchestrator giving proper and clear instructions of how i wanted it to look like
