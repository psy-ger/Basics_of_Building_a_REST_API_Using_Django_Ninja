# Basics_of_Building_a_REST_API_Using_Django_Ninja

This repository contains multiple small Django + Django-Ninja APIs implemented as separate apps:

- `tasks` - Task Manager API (CRUD tasks, token auth)
- `shop` - E-commerce API (products, cart, orders)
- `movies` - Movie Collection API (movies, genres, reviews)
- `blog` - Blog Platform API (posts, tags, comments)
- `monitoring` - Server Monitoring API (servers, metrics, alerts)
- `library` - Book Library API (books, authors, genres, rentals)
- `education` - Student Course Management API (students, courses, enrollments, grades)

All APIs are mounted under the Ninja API at `/api/v1/`. Swagger UI is available at `/api/docs/`.

Authentication
--------------
A simple token-based auth is implemented via the `tasks` app. To obtain a token (use superuser or any user):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/token/" -H "Content-Type: application/json" -d '{"username":"<user>","password":"<pass>"}'
```

Use the returned token in `Authorization` header for protected endpoints:

```
Authorization: Token <token_key>
```

Setup
-----
1. Create a virtual environment and activate it (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create migrations and apply:

```bash
python3 manage.py makemigrations
python3 manage.py migrate
```

4. Create a superuser to use admin and create test data:

```bash
python3 manage.py createsuperuser
```

5. Run the development server:

```bash
python3 manage.py runserver
```

API Overview & Examples
-----------------------
Open Swagger UI at `http://127.0.0.1:8000/api/docs/` to explore all endpoints and try requests interactively.

Common examples (replace `<token>` and IDs):

- Create a product (shop):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/products/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"name":"Laptop","description":"A nice laptop","price":1200.0,"stock":5}'
```

- Add an item to cart:

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/cart/add/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"product_id":1,"quantity":1}'
```

- Create a movie (movies):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/movies/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"title":"Inception","description":"Dream heist","release_date":"2010-07-16"}'
```

- Create a blog post (blog):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/posts/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"title":"Hello","body":"World"}'
```

- Submit a server metric (monitoring):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/servers/1/metrics/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"name":"cpu","value":95.0}'
```

- Rent a book (library):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/rentals/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"book_id":1,"days":14}'
```

- Enroll a student (education):

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/enroll/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"student_id":1,"course_id":1}'
```


