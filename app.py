from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import pickle
import numpy as np
import pandas as pd

# ------------------ Setup ------------------ #
app = FastAPI()

# Mount static directory (for CSS/images)
# app.mount("/static", StaticFiles(directory="static"), name="static")

# Jinja2 templates directory
templates = Jinja2Templates(directory="templates")

# ------------------ Load Models/Data ------------------ #
popular_df = pickle.load(open("popular.pkl", "rb"))
pt = pickle.load(open("pt.pkl", "rb"))
books = pickle.load(open("books.pkl", "rb"))
similarity_scores = pickle.load(open("similarity_scores.pkl", "rb"))

# ------------------ Routes ------------------ #

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """
    Home page showing popular books
    """
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "book_name": list(popular_df["Book-Title"].values),
            "author": list(popular_df["Book-Author"].values),
            "image": list(popular_df["Image-URL-M"].values),
            "votes": list(popular_df["num-rating"].values),
            "rating": list(popular_df["avg-rating"].values),
        },
    )


@app.get("/recommend", response_class=HTMLResponse)
async def recommend_page(request: Request):
    """
    Page for book recommendation input
    """
    return templates.TemplateResponse("recommend.html", {"request": request})


@app.post("/recommend_books", response_class=HTMLResponse)
async def recommend_books(request: Request, user_input: str = Form(...)):
    """
    Generate book recommendations based on user input
    """
    try:
        # Find the index of the input book
        index = np.where(pt.index == user_input)[0][0]

        # Get similar items
        similar_items = sorted(
            list(enumerate(similarity_scores[index])),
            key=lambda x: x[1],
            reverse=True
        )[1:5]

        data = []
        for i in similar_items:
            item = []
            temp_df = books[books["Book-Title"] == pt.index[i[0]]]
            item.extend(list(temp_df.drop_duplicates("Book-Title")["Book-Title"].values))
            item.extend(list(temp_df.drop_duplicates("Book-Title")["Book-Author"].values))
            item.extend(list(temp_df.drop_duplicates("Book-Title")["Image-URL-M"].values))
            data.append(item)

        print("Recommended Books:", data)

        return templates.TemplateResponse(
            "recommend.html",
            {"request": request, "data": data},
        )

    except IndexError:
        # Handle invalid book name gracefully
        error_msg = f"'{user_input}' not found in our database. Try another book!"
        return templates.TemplateResponse(
            "recommend.html",
            {"request": request, "data": [], "error": error_msg},
        )
