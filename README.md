# Cichleet – LeetCode Data Pipeline

## Overview
Cichleet is a data pipeline that scrapes LeetCode problem metadata and stores it in PostgreSQL for analytics and recommendation modeling.

## Features
- GraphQL-based scraping
- Retry handling
- Structured logging
- PostgreSQL storage

## Tech Stack
- Python
- Requests
- PostgreSQL
- Logging

## Setup

1. Create virtual environment
2. Install dependencies:
   pip install -r requirements.txt
3. Configure environment variables in `.env`
4. Run:
   python main.py

## Roadmap
- Content-based recommender
- Collaborative filtering
- Hybrid recommendation system