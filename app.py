from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import uuid
import sqlite3
from datetime import datetime

app = Flask(__name__)
# Image upload settings
UPLOAD_FOLDER = os.path.join("static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def allowed_file(filename):
    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# Create database and food knowledge table
def create_database():

    connection = sqlite3.connect("foodguard.db")

    # Existing user reports table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_name TEXT NOT NULL,
            brand TEXT,
            place TEXT NOT NULL,
            description TEXT NOT NULL,
            email TEXT,
            report_date TEXT
        )
    """)

    # New food knowledge table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS food_knowledge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_name TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL,
            common_adulterants TEXT NOT NULL,
            warning_signs TEXT NOT NULL,
            health_information TEXT NOT NULL,
            safety_tips TEXT NOT NULL,
            source_url TEXT
        )
    """)

    # Initial educational information
    food_items = [

        (
            "Milk",
            "Milk is a nutritious food that provides protein, calcium and other nutrients.",
            "Possible concerns include dilution with water and addition of starch or other substances.",
            "Unusual smell, colour or texture may indicate a quality or spoilage concern. These signs do not prove adulteration.",
            "Unsafe or contaminated milk may cause illness. Health effects depend on the contaminant.",
            "Buy milk from reliable sources, check packaging and expiry details, and store it correctly.",
            "https://www.eatrightindia.gov.in/dart/"
        ),

        (
            "Turmeric",
            "Turmeric is a yellow spice commonly used in Indian cooking.",
            "Possible concerns include non-permitted colours and unwanted fillers.",
            "Unusual colour or appearance may deserve attention, but appearance alone cannot identify adulterants.",
            "Some unauthorised colouring substances may pose health risks.",
            "Purchase sealed products from trusted sellers and check labels and food safety information.",
            "https://www.eatrightindia.gov.in/dart/"
        ),

        (
            "Honey",
            "Honey is a naturally sweet food produced by honeybees.",
            "Possible concerns include addition of sugar syrups or other sweetening substances.",
            "Texture, thickness and colour cannot reliably confirm honey purity.",
            "The nutritional quality may differ when other sweetening substances are added.",
            "Choose trusted brands, read product labels and seek appropriate laboratory testing when needed.",
            "https://www.eatrightindia.gov.in/dart/"
        ),

        (
            "Chilli Powder",
            "Chilli powder is a spice made from dried and ground chillies.",
            "Possible concerns include non-permitted artificial colours and unwanted foreign materials.",
            "Unexpected colour or visible foreign particles may be a reason for further investigation, not proof of adulteration.",
            "Certain unauthorised colours or contaminants may pose health risks.",
            "Buy properly labelled products from trusted sellers and avoid products with damaged packaging.",
            "https://www.eatrightindia.gov.in/dart/"
        ),

        (
            "Cooking Oil",
            "Cooking oil is used for preparing many Indian dishes.",
            "Possible concerns include mixing with other oils or contamination with unsuitable substances.",
            "Unusual smell, colour or appearance may indicate a quality concern, but cannot establish purity.",
            "Health effects depend on the type and amount of contaminant.",
            "Check labels, seals, manufacturing dates and buy oils from reliable sources.",
            "https://www.eatrightindia.gov.in/dart/"
        )
    ]

    connection.executemany("""
        INSERT OR IGNORE INTO food_knowledge
        (
            food_name,
            description,
            common_adulterants,
            warning_signs,
            health_information,
            safety_tips,
            source_url
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, food_items)

    connection.commit()
    connection.close()


@app.route("/")
def home():
    return render_template("home.html")



@app.route("/food")
def food():

    connection = sqlite3.connect("foodguard.db")
    connection.row_factory = sqlite3.Row

    foods = connection.execute("""
        SELECT * FROM food_knowledge
        ORDER BY food_name
    """).fetchall()

    connection.close()

    return render_template("food.html", foods=foods)


@app.route("/food/<int:food_id>")
def food_detail(food_id):

    connection = sqlite3.connect("foodguard.db")
    connection.row_factory = sqlite3.Row

    food = connection.execute(
        "SELECT * FROM food_knowledge WHERE id = ?",
        (food_id,)
    ).fetchone()

    connection.close()

    if food is None:
        return "Food item not found", 404

    return render_template("food_detail.html", food=food)

@app.route("/resources")
def resources():
    return render_template("resources.html")

@app.route("/api/food-info/<food_name>")
def get_food_info(food_name):

    connection = sqlite3.connect("foodguard.db")
    connection.row_factory = sqlite3.Row

    food = connection.execute(
        """
        SELECT * FROM food_knowledge
        WHERE LOWER(food_name) = LOWER(?)
        """,
        (food_name,)
    ).fetchone()

    connection.close()

    if food is None:
        return jsonify({"error": "Food information not found"}), 404

    return jsonify(dict(food))



@app.route("/chatbot")
def chatbot():
    return render_template("chatbot.html")


@app.route("/analyze", methods=["GET", "POST"])
def analyze():

    if request.method == "POST":

        food_type = request.form.get("food_type", "").strip()
        image = request.files.get("food_image")

        if not food_type or not image or image.filename == "":
            return render_template(
                "image_analysis.html",
                error="Please select a food category and upload an image."
            )

        if not allowed_file(image.filename):
            return render_template(
                "image_analysis.html",
                error="Please upload JPG, JPEG, PNG or WEBP images only."
            )

        extension = secure_filename(image.filename).rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{extension}"

        image_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        image.save(image_path)

        return render_template(
            "image_analysis.html",
            uploaded_image="/" + image_path.replace("\\", "/"),
            food_type=food_type,
            analyzed=True
        )

    return render_template("image_analysis.html")


@app.route("/report", methods=["GET", "POST"])
def report():

    if request.method == "POST":

        food_name = request.form.get("food_name", "").strip()
        brand = request.form.get("brand", "").strip()
        place = request.form.get("place", "").strip()
        description = request.form.get("description", "").strip()
        email = request.form.get("email", "").strip()

        if not food_name or not place or not description:
            return "Please fill in all required fields.", 400

        connection = sqlite3.connect("foodguard.db")

        connection.execute("""
            INSERT INTO reports
            (food_name, brand, place, description, email, report_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            food_name,
            brand,
            place,
            description,
            email,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()
        connection.close()

        return render_template("report.html", submitted=True)

    return render_template("report.html")


@app.route("/admin")
def admin():

    connection = sqlite3.connect("foodguard.db")

    cursor = connection.cursor()

    # Get all reports
    cursor.execute(
        "SELECT * FROM reports ORDER BY id DESC"
    )

    reports = cursor.fetchall()

    # Count reports by food category
    cursor.execute("""
        SELECT food_name, COUNT(*)
        FROM reports
        GROUP BY food_name
        ORDER BY COUNT(*) DESC
    """)

    category_counts = cursor.fetchall()

    connection.close()

    return render_template(
        "admin.html",
        reports=reports,
        category_counts=category_counts
    )
def add_quality_column():

    connection = sqlite3.connect("foodguard.db")

    columns = connection.execute(
        "PRAGMA table_info(food_knowledge)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "quality_indicators" not in column_names:
        connection.execute("""
            ALTER TABLE food_knowledge
            ADD COLUMN quality_indicators TEXT
        """)

    quality_data = {
        "Milk": """
            Check the sealed packaging, expiry date,
            storage instructions and manufacturer details.
            Keep milk refrigerated as instructed.
        """,

        "Turmeric": """
            Check the ingredient label, packaging seal,
            manufacturing date and expiry date.
            Prefer products from reliable sellers.
        """,

        "Honey": """
            Check the ingredient list, packaging seal,
            manufacturer details and expiry date.
            Appearance alone cannot establish purity.
        """,

        "Chilli Powder": """
            Check the ingredient label, packaging seal,
            colour consistency, manufacturing date
            and expiry date. Colour alone cannot prove quality.
        """,

        "Cooking Oil": """
            Check the oil type, ingredient label,
            packaging seal, expiry date and storage instructions.
            Avoid products with damaged or leaking packaging.
        """
    }

    for food_name, indicators in quality_data.items():

        connection.execute("""
            UPDATE food_knowledge
            SET quality_indicators = ?
            WHERE LOWER(food_name) = LOWER(?)
        """, (indicators.strip(), food_name))

    connection.commit()
    connection.close()

    print("Food quality information updated successfully!")

def add_more_foods():

    connection = sqlite3.connect("foodguard.db")

    new_foods = [

        (
            "Black Pepper",
            "Black pepper is a commonly used Indian spice.",
            "Possible adulterants may include papaya seeds and other foreign materials.",
            "Check for unusual foreign particles, damaged packaging or unclear labels.",
            "Poor-quality or contaminated spices may affect food safety.",
            "Buy sealed products from reliable sellers and check the ingredient label.",
            "https://www.eatrightindia.gov.in/dart/",
            "Check packaging, ingredients, manufacturer details and expiry date. Appearance alone cannot confirm purity."
        ),

        (
            "Sugar",
            "Sugar is commonly used as a sweetener in Indian food and beverages.",
            "Possible impurities or foreign materials may be present in poor-quality products.",
            "Look for damaged packaging, unusual foreign particles or unclear product information.",
            "Contaminated food products may create health risks.",
            "Buy properly sealed sugar and store it in a clean, dry container.",
            "https://www.eatrightindia.gov.in/dart/",
            "Check the packaging seal, ingredient information and expiry or best-before date."
        ),

        (
            "Tea Powder",
            "Tea powder is widely used to prepare tea in Indian households.",
            "Possible adulteration may involve exhausted tea leaves or unauthorised added colours.",
            "Check for unusual colour, foreign particles and unclear ingredient information.",
            "Contaminated or unauthorised additives may affect consumer health.",
            "Choose sealed products from reliable brands and check product details.",
            "https://www.eatrightindia.gov.in/dart/",
            "Check ingredients, packaging, manufacturer details and expiry date. Colour alone cannot prove quality."
        ),

        (
            "Coffee Powder",
            "Coffee powder is used to prepare coffee and other beverages.",
            "Possible adulterants may include undeclared fillers such as certain cereal powders or chicory.",
            "Check the ingredient list and whether chicory or other ingredients are declared.",
            "Poor-quality or contaminated products may affect food safety.",
            "Purchase sealed coffee products and read the ingredient label carefully.",
            "https://www.eatrightindia.gov.in/dart/",
            "Check the ingredient list, packaging seal and expiry date. Chicory is not an adulterant when properly declared."
        ),

        (
            "Salt",
            "Salt is commonly used in Indian cooking and food preparation.",
            "Possible impurities may include insoluble foreign materials.",
            "Check for damaged packaging, foreign particles and unclear product information.",
            "Contaminated salt may affect food safety.",
            "Buy properly packaged salt and store it in a clean, dry place.",
            "https://www.eatrightindia.gov.in/dart/",
            "Check the label, packaging seal, manufacturer details and expiry or best-before date."
        )
    ]

    connection.executemany("""
        INSERT OR IGNORE INTO food_knowledge
        (food_name, description, common_adulterants,
         warning_signs, health_information, safety_tips,
         source_url, quality_indicators)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, new_foods)

    connection.commit()
    connection.close()

    print("Five additional food items added successfully!")

# Initialize the database when the Flask application starts
create_database()
add_quality_column()
add_more_foods()

if __name__ == "__main__":
    app.run(debug=True)
