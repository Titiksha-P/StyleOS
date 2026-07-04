# StyleOS

### A smart wardrobe and outfit recommendation web app built for Modern Application Development - I

StyleOS is a Flask-based web application that helps users decide what to wear from clothes they already own. It supports **Women, Men and Kids**, and gives complete outfit suggestions based on occasion, weather, color mood, fit preference and wardrobe availability.

This project is designed for the **Modern Application Development - I** course. It uses the technologies expected in the course: **HTML, CSS, JavaScript, Flask, REST APIs and SQLite**.

---

## Why I Built This

Many people have enough clothes, but still feel confused while choosing an outfit. The problem is not always shopping. The problem is coordination.

StyleOS tries to solve this by helping users:

- remember what they already own,
- combine items better,
- avoid repeating the same outfits,
- choose looks based on real situations,
- understand why an outfit was suggested,
- save successful looks,
- and slowly learn what works for them.

The long-term vision is much bigger, but this Version 1 is built as a working MAD-1 web application.

---

## User Categories

StyleOS is not only for women. The system supports three profile types:

### Women

Supports western, ethnic, office, casual, party, festive and presentation looks. It can also include jewellery, bags, makeup direction and hairstyle accessories.

### Men

Supports casual, formal, business, travel, traditional and daily looks. It can include footwear, watches, belts and accessories.

### Kids

Supports school, casual, party, festival, travel and seasonal outfits. Kids suggestions focus more on comfort, weather and practicality.

---

## Main Features

## 1. Secure Authentication

Users can register, login and logout. Passwords are stored using hashing instead of plain text.

Implemented using:

- Flask sessions
- Werkzeug password hashing
- SQLite users table

---

## 2. Digital Wardrobe

Users can add and manage wardrobe items such as:

- tops,
- shirts,
- trousers,
- jeans,
- dresses,
- ethnic wear,
- formal wear,
- footwear,
- bags,
- jewellery,
- watches,
- belts,
- scarves,
- hair accessories,
- makeup,
- and other accessories.

Each item can store:

- name,
- category,
- color,
- fabric,
- pattern,
- occasion,
- size label,
- fit type,
- garment measurements,
- warmth level,
- comfort score,
- times worn,
- and notes.

This makes the wardrobe more useful than a normal item list.

---

## 3. Five-Minute Quick Style

The user answers a short form instead of filling a long questionnaire.

Inputs include:

- occasion,
- weather,
- color mood,
- and fit preference.

StyleOS then generates outfit suggestions quickly from the user's own wardrobe.

---

## 4. Three Outfit Recommendation Modes

StyleOS gives three different styling directions:

### Safe Match

A practical outfit using familiar, comfortable and reliable items.

### Balanced Variation

A wearable outfit that adds a slightly different item or color choice.

### Style Experiment

A more creative look while still respecting occasion, comfort and weather.

This makes the app feel more intelligent than giving only one outfit.

---

## 5. Complete Look Suggestions

StyleOS does not suggest only a top and bottom. Depending on the user's profile and wardrobe, it can suggest:

- clothing,
- footwear,
- jewellery,
- watch,
- belt,
- bag,
- makeup,
- hair accessory,
- and other styling items.

The goal is to help the user build a complete look, not just a partial outfit.

---

## 6. Measurement-Aware Fit Estimate

StyleOS includes a simple fit engine.

It compares body measurements with garment measurements using:

```text
Garment Ease = Garment Measurement - Body Measurement
```

It can classify fit as:

- potentially restrictive,
- comfortably fitted,
- regular fit,
- relaxed fit,
- loose / oversized fit,
- or low-confidence estimate.

This is not a tailoring tool, but it gives the user a useful idea of how an item may feel.

---

## 7. Fit Confidence

The app does not pretend that every prediction is perfect.

It shows fit confidence as:

- High,
- Moderate,
- or Low.

If enough measurements are available, confidence is higher. If measurements are missing, the app clearly treats it as an estimate.

---

## 8. Why This Outfit?

Every recommendation includes a simple explanation.

Example:

> This look was created for Presentation and hot weather. Light fabrics and breathable layers are better for hot weather. Selected colors: navy, white, silver. Fit confidence: High.

This makes the recommendation easier to trust and easier to explain during the project viva.

---

## 9. Weather-Based Styling

StyleOS includes weather rules for:

- hot weather,
- rainy weather,
- cold weather,
- and normal weather.

For example:

- hot weather prefers cotton, linen and light fabrics,
- rainy weather avoids white and suede-like items,
- cold weather prefers jackets and layers.

This is implemented through a simple internal API and rule-based logic.

---

## 10. Saved Looks

Users can save outfit recommendations they like.

Saved looks include:

- title,
- recommendation mode,
- selected items,
- explanation,
- date created,
- and feedback later.

This creates a personal outfit history.

---

## 11. Complete Look Success Memory

After saving a look, the user can record:

- comfort,
- confidence,
- satisfaction,
- fit accuracy,
- and notes.

This is the first version of StyleOS's learning memory. In future, these feedback patterns can improve recommendations automatically.

---

## 12. Wardrobe Insights

The analytics page shows:

- most worn items,
- least worn items,
- color distribution,
- and category distribution.

This helps users understand their wardrobe better and notice underused items.

---

## 13. Interactive 3D-Style Studio

StyleOS includes a browser-based visual studio using HTML, CSS and JavaScript.

Users can:

- rotate the avatar,
- zoom in and out,
- and change cloth motion intensity.

This is a MAD-1 compatible implementation of the 3D visualization idea without using heavy external 3D libraries.

---

## 14. Cloth-Motion Experiment

The visual studio includes a simple cloth-motion slider. It changes the motion behavior of the outfit area.

This feature represents the idea of fabric movement in a simple way suitable for the project scope.

---

## 15. Camera Try-On Foundation

StyleOS includes a browser camera try-on page.

It supports:

- camera permission,
- live camera preview,
- garment overlay,
- horizontal adjustment,
- vertical adjustment,
- scale adjustment,
- and manual calibration.

This is not a full AI try-on model. It is a working foundation built using browser APIs and JavaScript.

---

## 16. REST API Support

The project includes simple APIs:

| API | Purpose |
| --- | --- |
| `GET /api/wardrobe` | Returns wardrobe items |
| `POST /api/recommendations` | Generates outfit recommendations |
| `GET /api/weather-suggestion` | Returns weather styling rules |

This satisfies the API implementation part of MAD-1.

---

## Technology Stack

| Technology | Use |
| --- | --- |
| HTML | Page structure |
| CSS | Styling and responsive layout |
| JavaScript | Interactivity, camera, studio controls |
| Flask | Backend web framework |
| SQLite | Database |
| Jinja2 | Dynamic templates |
| Werkzeug | Password hashing |

---

## Project Structure

```text
StyleOS_MAD1/
│
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── wardrobe.html
│   ├── quick_style.html
│   ├── looks.html
│   ├── analytics.html
│   ├── studio.html
│   └── try_on.html
│
├── static/
│   ├── css/style.css
│   └── js/
│       ├── main.js
│       ├── studio.js
│       └── tryon.js
│
├── docs/
│   ├── API.md
│   └── DATABASE.md
│
└── instance/
    └── styleos.sqlite3
```

---

## How To Run

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

Windows:

```bash
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## Demo Account

You can create demo data by opening:

```text
http://127.0.0.1:5000/seed-demo
```

Then login with:

```text
Email: demo@styleos.local
Password: demo123
```

---

## MAD-1 Concepts Covered

This project demonstrates:

- Flask routing,
- templates using Jinja2,
- forms and validation,
- authentication,
- password hashing,
- sessions,
- SQLite database design,
- CRUD operations,
- REST APIs,
- JavaScript interactivity,
- responsive frontend,
- database-driven recommendations,
- and basic analytics.

---

## What Makes StyleOS Different

Most fashion apps focus on shopping or showing trends.

StyleOS focuses on clothes the user already owns.

The main idea is:

```text
Existing Wardrobe
+ Occasion
+ Weather
+ Fit Preference
+ User Category
+ Past Feedback
= Better Outfit Decision
```

This makes the project practical, personal and product-oriented.

---

## Limitations

StyleOS Version 1 does not claim perfect AI accuracy.

Current limitations:

- fit is an estimate, not a tailoring guarantee,
- camera try-on uses manual overlay adjustment,
- 3D studio is a visual prototype,
- recommendations are rule-based,
- weather is rule-based instead of live weather by default.

These choices keep the project realistic and aligned with MAD-1.

---

## Future Scope

Future versions can include:

- real weather API integration,
- image upload for wardrobe items,
- AI-based clothing detection,
- pose estimation,
- virtual try-on,
- personalized ML recommendations,
- advanced fit prediction,
- mobile app version,
- shopping assistant,
- and brand partnerships.

The goal is to slowly turn StyleOS from a student project into a serious fashion-tech product.

---

## Creator

**Titiksha Pattanayak**

AI and Data Science enthusiast interested in fashion technology, personalization, computer vision, product development and research-oriented problem solving.

---

## Final Vision

StyleOS starts as a MAD-1 web application, but the idea is much larger:

> Help people understand their wardrobe, build complete looks, reduce decision stress, and make personal styling more intelligent.


---

## Demo Database and Login Details

This project includes a ready-to-test SQLite database:

```text
instance/styleos.db
```

The database is already pre-filled with demo data so the project can be tested immediately after setup.

Included demo data:

- 10 Indian demo users
- 100 wardrobe items across Women, Men and Kids profiles
- 49 saved/generated outfit looks
- 45 feedback records
- sample wardrobe usage data for analytics

Default login credentials:

```text
Admin account: admin@styleos.com / admin123
Demo account:  demo@styleos.com / demo123
```

The database can also be recreated anytime using:

```bash
python seed.py
```

The file `schema.sql` contains the full database structure, and `seed.py` regenerates the demo users, wardrobe items, saved looks, feedback and analytics data.
