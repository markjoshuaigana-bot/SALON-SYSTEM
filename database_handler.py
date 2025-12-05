import sqlite3

class DatabaseHandler:
    def __init__(self, db_name="salon_database.db"):  
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Create and return a database connection"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create services table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS services (
                service_name TEXT PRIMARY KEY,
                price REAL NOT NULL,
                duration_hours REAL NOT NULL
            )
        ''')
        
        # Create stylists table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stylists (
                stylist_name TEXT PRIMARY KEY,
                role TEXT NOT NULL,
                availability_days TEXT NOT NULL,
                max_per_day INTEGER NOT NULL,
                max_concurrent INTEGER DEFAULT 2
            )
        ''')
        
        # Create service_stylist_mapping table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS service_stylist_mapping (
                service_name TEXT NOT NULL,
                stylist_name TEXT NOT NULL,
                PRIMARY KEY (service_name, stylist_name)
            )
        ''')
        
        # Create service_products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS service_products (
                service_name TEXT NOT NULL,
                product_name TEXT NOT NULL,
                PRIMARY KEY (service_name, product_name)
            )
        ''')
        
        # Create appointments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                appointment_number INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                gender TEXT NOT NULL,
                age INTEGER NOT NULL,
                contact TEXT NOT NULL,
                service TEXT NOT NULL,
                price REAL NOT NULL,
                stylist TEXT NOT NULL,
                stylist_role TEXT NOT NULL,
                product TEXT NOT NULL,
                date TEXT NOT NULL,
                weekday TEXT NOT NULL,
                time TEXT NOT NULL,
                start_dt TEXT NOT NULL,
                end_dt TEXT NOT NULL,
                duration_hours REAL NOT NULL,
                schedule TEXT NOT NULL,
                notes TEXT,
                status TEXT DEFAULT 'Scheduled',
                created_at TEXT NOT NULL,
                type TEXT NOT NULL,
                queue_position INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        
        # Check if tables are empty, then insert initial data
        cursor.execute("SELECT COUNT(*) FROM services")
        if cursor.fetchone()[0] == 0:
            self.insert_initial_data(cursor, conn)
        
        conn.close()
    
    def insert_initial_data(self, cursor, conn):
        """Insert initial data into the database"""
        # Insert services
        services = [
            ("Haircut (Men)", 200, 1.0),
            ("Haircut (Women)", 250, 1.0),
            ("Hair Color", 500, 5.0),
            ("Hair Treatment", 700, 2.0),
            ("Manicure", 250, 1.0),
            ("Pedicure", 300, 1.0),
            ("Makeup", 800, 2.0),
            ("Facial Spa", 600, 1.5),
            ("Eyelash Extension", 900, 1.0),
            ("Rebond", 1500, 6.0),
            ("Keratin Treatment", 1200, 2.5),
            ("Hair Spa", 800, 2.0),
            ("Scalp Treatment", 600, 1.5),
            ("Hair Glossing", 400, 1.0),
            ("Brazilian Blowout", 2000, 3.5),
            ("Balayage", 1800, 3.0),
            ("Ombre", 1600, 2.5),
            ("Highlights", 900, 2.0),
            ("Full Set Lashes", 1200, 2.5),
            ("Lash Fill", 600, 1.5),
            ("Gel Manicure", 400, 1.5),
            ("Acrylic Nails", 500, 2.0),
            ("SNS Nails", 450, 1.5),
            ("Foot Spa", 350, 1.0),
            ("Body Massage", 1000, 1.5)
        ]
        cursor.executemany("INSERT OR IGNORE INTO services VALUES (?, ?, ?)", services)
        
        # Insert stylists
        stylists = [
            ("Dyosay Dyibinay", "Senior Stylist", "Monday,Tuesday,Friday", 3, 2),
            ("Amiellita", "Color Specialist", "Wednesday,Thursday,Saturday", 2, 2),
            ("Markalou", "Nail & Makeup Artist", "Monday,Thursday,Sunday", 3, 2),
            ("Juan Dela Cruz", "Junior Stylist", "Tuesday,Wednesday,Saturday,Sunday", 4, 2),
            ("Maria Santos", "Spa Specialist", "Monday,Wednesday,Friday,Sunday", 3, 2),
            ("Carlos Reyes", "Hair Treatment Expert", "Tuesday,Thursday,Saturday", 3, 2),
            ("Sophia Rodriguez", "Rebond Specialist", "Monday,Wednesday,Friday", 2, 2),
            ("James Wilson", "Color Technician", "Tuesday,Thursday,Saturday", 3, 2),
            ("Lisa Thompson", "Lash Expert", "Monday,Wednesday,Friday,Saturday", 4, 2),
            ("Robert Garcia", "Senior Colorist", "Tuesday,Thursday,Friday,Sunday", 3, 2)
        ]
        cursor.executemany("INSERT OR IGNORE INTO stylists VALUES (?, ?, ?, ?, ?)", stylists)
        
        # Insert service-stylist mappings
        mappings = [
            ("Haircut (Men)", "Dyosay Dyibinay"),
            ("Haircut (Men)", "Juan Dela Cruz"),
            ("Haircut (Women)", "Dyosay Dyibinay"),
            ("Haircut (Women)", "Juan Dela Cruz"),
            ("Hair Color", "Dyosay Dyibinay"),
            ("Hair Color", "Amiellita"),
            ("Hair Color", "Markalou"),
            ("Hair Color", "Juan Dela Cruz"),
            ("Hair Color", "Maria Santos"),
            ("Hair Color", "Carlos Reyes"),
            ("Hair Color", "Sophia Rodriguez"),
            ("Hair Color", "James Wilson"),
            ("Hair Color", "Lisa Thompson"),
            ("Hair Color", "Robert Garcia"),
            ("Hair Treatment", "Carlos Reyes"),
            ("Hair Treatment", "Amiellita"),
            ("Manicure", "Markalou"),
            ("Manicure", "Maria Santos"),
            ("Pedicure", "Markalou"),
            ("Pedicure", "Maria Santos"),
            ("Makeup", "Markalou"),
            ("Facial Spa", "Maria Santos"),
            ("Eyelash Extension", "Markalou"),
            ("Eyelash Extension", "Lisa Thompson"),
            ("Rebond", "Sophia Rodriguez"),
            ("Rebond", "Carlos Reyes"),
            ("Keratin Treatment", "Carlos Reyes"),
            ("Keratin Treatment", "Sophia Rodriguez"),
            ("Hair Spa", "Maria Santos"),
            ("Hair Spa", "Carlos Reyes"),
            ("Scalp Treatment", "Maria Santos"),
            ("Scalp Treatment", "Carlos Reyes"),
            ("Hair Glossing", "Amiellita"),
            ("Hair Glossing", "Robert Garcia"),
            ("Brazilian Blowout", "Sophia Rodriguez"),
            ("Brazilian Blowout", "Carlos Reyes"),
            ("Balayage", "James Wilson"),
            ("Balayage", "Robert Garcia"),
            ("Ombre", "James Wilson"),
            ("Ombre", "Robert Garcia"),
            ("Highlights", "Amiellita"),
            ("Highlights", "James Wilson"),
            ("Full Set Lashes", "Lisa Thompson"),
            ("Full Set Lashes", "Markalou"),
            ("Lash Fill", "Lisa Thompson"),
            ("Lash Fill", "Markalou"),
            ("Gel Manicure", "Markalou"),
            ("Gel Manicure", "Maria Santos"),
            ("Acrylic Nails", "Markalou"),
            ("Acrylic Nails", "Maria Santos"),
            ("SNS Nails", "Markalou"),
            ("SNS Nails", "Maria Santos"),
            ("Foot Spa", "Maria Santos"),
            ("Body Massage", "Maria Santos")
        ]
        cursor.executemany("INSERT OR IGNORE INTO service_stylist_mapping VALUES (?, ?)", mappings)
        
        # Insert service products
        products = [
            ("Haircut (Men)", "Shampoo"),
            ("Haircut (Men)", "Conditioner"),
            ("Haircut (Men)", "Hair Serum"),
            ("Haircut (Men)", "Styling Gel"),
            ("Haircut (Men)", "Hair Spray"),
            ("Haircut (Women)", "Shampoo"),
            ("Haircut (Women)", "Conditioner"),
            ("Haircut (Women)", "Hair Mask"),
            ("Haircut (Women)", "Heat Protectant"),
            ("Haircut (Women)", "Hair Serum"),
            ("Hair Color", "Color Developer"),
            ("Hair Color", "Ammonia-Free Color"),
            ("Hair Color", "Color Brush"),
            ("Hair Color", "Mixing Bowl"),
            ("Hair Color", "Color Gloves"),
            ("Hair Color", "Color Protect Shampoo"),
            ("Hair Color", "Color Sealant"),
            ("Hair Treatment", "Keratin Complex"),
            ("Hair Treatment", "Treatment Mask"),
            ("Hair Treatment", "Heat Activator"),
            ("Hair Treatment", "Scalp Serum"),
            ("Hair Treatment", "Hair Repair Cream"),
            ("Rebond", "Rebond Complete Treatment Set (Includes: Clarifying Shampoo, Rebonding Cream, Neutralizing Lotion, Heat Protectant, Ceramic Flat Iron, Rebond Serum, Aftercare Kit)"),
            ("Keratin Treatment", "Keratin Shampoo"),
            ("Keratin Treatment", "Keratin Complex"),
            ("Keratin Treatment", "Smoothing Cream"),
            ("Keratin Treatment", "Sealant"),
            ("Keratin Treatment", "After Treatment Mask"),
            ("Hair Spa", "Scalp Scrub"),
            ("Hair Spa", "Spa Shampoo"),
            ("Hair Spa", "Hot Oil Treatment"),
            ("Hair Spa", "Deep Conditioner"),
            ("Hair Spa", "Scalp Massager"),
            ("Scalp Treatment", "Scalp Detox"),
            ("Scalp Treatment", "Anti-Dandruff Shampoo"),
            ("Scalp Treatment", "Scalp Serum"),
            ("Scalp Treatment", "Scalp Massage Oil"),
            ("Hair Glossing", "Glossing Treatment"),
            ("Hair Glossing", "Shine Serum"),
            ("Hair Glossing", "Color Gloss"),
            ("Brazilian Blowout", "Brazilian Solution"),
            ("Brazilian Blowout", "Acai Cream"),
            ("Brazilian Blowout", "Blowout Spray"),
            ("Brazilian Blowout", "Finishing Serum"),
            ("Balayage", "Lightening Powder"),
            ("Balayage", "Developer 30vol"),
            ("Balayage", "Balayage Board"),
            ("Balayage", "Toner"),
            ("Balayage", "Freehand Brush"),
            ("Ombre", "Lightening Cream"),
            ("Ombre", "Developer 20vol"),
            ("Ombre", "Color Brush"),
            ("Ombre", "Toning Shampoo"),
            ("Highlights", "Highlighting Cap"),
            ("Highlights", "Lightener"),
            ("Highlights", "Developer 40vol"),
            ("Highlights", "Foils"),
            ("Highlights", "Toning Conditioner"),
            ("Manicure", "Nail Polish Remover"),
            ("Manicure", "Cuticle Oil"),
            ("Manicure", "Nail File"),
            ("Manicure", "Base Coat"),
            ("Manicure", "Color Polish"),
            ("Manicure", "Top Coat"),
            ("Manicure", "Hand Cream"),
            ("Pedicure", "Foot Soak"),
            ("Pedicure", "Foot Scrub"),
            ("Pedicure", "Callus Remover"),
            ("Pedicure", "Nail Polish"),
            ("Pedicure", "Foot Lotion"),
            ("Gel Manicure", "Gel Base Coat"),
            ("Gel Manicure", "Gel Color"),
            ("Gel Manicure", "Gel Top Coat"),
            ("Gel Manicure", "LED/Lamp"),
            ("Gel Manicure", "Gel Cleanser"),
            ("Acrylic Nails", "Acrylic Powder"),
            ("Acrylic Nails", "Acrylic Liquid"),
            ("Acrylic Nails", "Nail Tips"),
            ("Acrylic Nails", "Nail Glue"),
            ("Acrylic Nails", "Nail Forms"),
            ("SNS Nails", "SNS Powder"),
            ("SNS Nails", "SNS Base Coat"),
            ("SNS Nails", "Activator"),
            ("SNS Nails", "SNS Top Coat"),
            ("Eyelash Extension", "Lash Cleanser"),
            ("Eyelash Extension", "Lash Primer"),
            ("Eyelash Extension", "Individual Lashes"),
            ("Eyelash Extension", "Lash Adhesive"),
            ("Eyelash Extension", "Lash Sealer"),
            ("Eyelash Extension", "Micro Brushes"),
            ("Full Set Lashes", "Lash Map"),
            ("Full Set Lashes", "Various Lash Curls"),
            ("Full Set Lashes", "Medical Tape"),
            ("Full Set Lashes", "Lash Glue"),
            ("Full Set Lashes", "Isolation Tweezers"),
            ("Lash Fill", "Lash Remover"),
            ("Lash Fill", "Cleansing Solution"),
            ("Lash Fill", "Replacement Lashes"),
            ("Lash Fill", "Bonding Agent"),
            ("Facial Spa", "Facial Cleanser"),
            ("Facial Spa", "Exfoliating Scrub"),
            ("Facial Spa", "Steamer"),
            ("Facial Spa", "Extraction Tools"),
            ("Facial Spa", "Facial Mask"),
            ("Facial Spa", "Toner"),
            ("Facial Spa", "Moisturizer"),
            ("Facial Spa", "Sunscreen"),
            ("Foot Spa", "Antiseptic Solution"),
            ("Foot Spa", "Epsom Salt"),
            ("Foot Spa", "Foot Mask"),
            ("Foot Spa", "Massage Oil"),
            ("Body Massage", "Massage Oil"),
            ("Body Massage", "Essential Oils"),
            ("Body Massage", "Hot Stones"),
            ("Body Massage", "Massage Cream"),
            ("Makeup", "Primer"),
            ("Makeup", "Foundation"),
            ("Makeup", "Concealer"),
            ("Makeup", "Powder"),
            ("Makeup", "Blush"),
            ("Makeup", "Eyeshadow Palette"),
            ("Makeup", "Mascara"),
            ("Makeup", "Eyeliner"),
            ("Makeup", "Lipstick"),
            ("Makeup", "Setting Spray"),
            ("Makeup", "Makeup Brushes"),
            ("Makeup", "Beauty Blender")
        ]
        cursor.executemany("INSERT OR IGNORE INTO service_products VALUES (?, ?)", products)
        
        conn.commit()