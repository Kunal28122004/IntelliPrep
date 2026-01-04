"""
Database initialization script.
Creates tables and preloads 40-50 questions into the database.
"""
from app.database import engine, Base, SessionLocal
from app.models import Question


def create_tables():
    """Create all database tables."""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")


def load_questions():
    """Load 40-50 questions into the database."""
    db = SessionLocal()
    
    try:
        # Check if questions already exist
        existing_count = db.query(Question).count()
        if existing_count > 0:
            print(f"Questions already loaded ({existing_count} questions). Skipping.")
            return
        
        questions_data = [
            # APTITUDE - MATHEMATICS (Easy)
            {
                "text": "What is 15% of 200?",
                "domain": "Aptitude",
                "topic": "Mathematics",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "20",
                "option_b": "25",
                "option_c": "30",
                "option_d": "35"
            },
            {
                "text": "If a train travels 120 km in 2 hours, what is its speed?",
                "domain": "Aptitude",
                "topic": "Mathematics",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "50 km/h",
                "option_b": "60 km/h",
                "option_c": "70 km/h",
                "option_d": "80 km/h"
            },
            {
                "text": "What is the value of 2^3 + 3^2?",
                "domain": "Aptitude",
                "topic": "Mathematics",
                "difficulty": "Easy",
                "correct_answer": "D",
                "option_a": "15",
                "option_b": "16",
                "option_c": "17",
                "option_d": "17"
            },
            {
                "text": "If 5x - 3 = 12, what is the value of x?",
                "domain": "Aptitude",
                "topic": "Mathematics",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "2",
                "option_b": "2.5",
                "option_c": "3",
                "option_d": "3.5"
            },
            # APTITUDE - MATHEMATICS (Medium)
            {
                "text": "A shopkeeper marks his goods 25% above cost price and allows 10% discount. What is his profit percentage?",
                "domain": "Aptitude",
                "topic": "Mathematics",
                "difficulty": "Medium",
                "correct_answer": "B",
                "option_a": "12.5%",
                "option_b": "12.5%",
                "option_c": "15%",
                "option_d": "17.5%"
            },
            {
                "text": "If the ratio of A:B is 3:4 and B:C is 5:6, what is A:C?",
                "domain": "Aptitude",
                "topic": "Mathematics",
                "difficulty": "Medium",
                "correct_answer": "A",
                "option_a": "5:8",
                "option_b": "3:6",
                "option_c": "4:5",
                "option_d": "2:3"
            },
            {
                "text": "A number when divided by 5 leaves remainder 3. What is the remainder when the square of this number is divided by 5?",
                "domain": "Aptitude",
                "topic": "Mathematics",
                "difficulty": "Medium",
                "correct_answer": "C",
                "option_a": "0",
                "option_b": "1",
                "option_c": "4",
                "option_d": "3"
            },
            # APTITUDE - LOGICAL REASONING (Easy)
            {
                "text": "Complete the series: 2, 4, 8, 16, ?",
                "domain": "Aptitude",
                "topic": "Logical Reasoning",
                "difficulty": "Easy",
                "correct_answer": "D",
                "option_a": "24",
                "option_b": "28",
                "option_c": "30",
                "option_d": "32"
            },
            {
                "text": "If all roses are flowers and some flowers are red, which statement must be true?",
                "domain": "Aptitude",
                "topic": "Logical Reasoning",
                "difficulty": "Easy",
                "correct_answer": "A",
                "option_a": "Some roses may be red",
                "option_b": "All roses are red",
                "option_c": "No roses are red",
                "option_d": "All red things are roses"
            },
            {
                "text": "Find the odd one out: Apple, Mango, Carrot, Banana",
                "domain": "Aptitude",
                "topic": "Logical Reasoning",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "Apple",
                "option_b": "Mango",
                "option_c": "Carrot",
                "option_d": "Banana"
            },
            # APTITUDE - LOGICAL REASONING (Medium)
            {
                "text": "In a certain code, 'COMPUTER' is written as 'RFUVQNPC'. How is 'SCIENCE' written in that code?",
                "domain": "Aptitude",
                "topic": "Logical Reasoning",
                "difficulty": "Medium",
                "correct_answer": "B",
                "option_a": "TFJDBSF",
                "option_b": "TFJDBOF",
                "option_c": "TFJDBPG",
                "option_d": "TFJDBOH"
            },
            {
                "text": "A is B's sister. C is B's mother. D is C's father. E is D's mother. How is A related to D?",
                "domain": "Aptitude",
                "topic": "Logical Reasoning",
                "difficulty": "Medium",
                "correct_answer": "C",
                "option_a": "Grandfather",
                "option_b": "Grandmother",
                "option_c": "Granddaughter",
                "option_d": "Sister"
            },
            # APTITUDE - VERBAL (Easy)
            {
                "text": "Choose the synonym of 'Abundant':",
                "domain": "Aptitude",
                "topic": "Verbal",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "Scarce",
                "option_b": "Limited",
                "option_c": "Plentiful",
                "option_d": "Rare"
            },
            {
                "text": "Choose the antonym of 'Brave':",
                "domain": "Aptitude",
                "topic": "Verbal",
                "difficulty": "Easy",
                "correct_answer": "D",
                "option_a": "Bold",
                "option_b": "Courageous",
                "option_c": "Strong",
                "option_d": "Cowardly"
            },
            # TECHNICAL - PYTHON (Easy)
            {
                "text": "What is the output of: print(2 + 3 * 4)?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "20",
                "option_b": "18",
                "option_c": "14",
                "option_d": "16"
            },
            {
                "text": "Which of the following is used to define a function in Python?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Easy",
                "correct_answer": "A",
                "option_a": "def",
                "option_b": "function",
                "option_c": "define",
                "option_d": "func"
            },
            {
                "text": "What is the output of: 'Hello'[1:3]?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "He",
                "option_b": "el",
                "option_c": "ll",
                "option_d": "lo"
            },
            {
                "text": "Which data type is mutable in Python?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "String",
                "option_b": "Tuple",
                "option_c": "List",
                "option_d": "Integer"
            },
            {
                "text": "What does len([1, 2, 3]) return?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "2",
                "option_b": "4",
                "option_c": "3",
                "option_d": "1"
            },
            # TECHNICAL - PYTHON (Medium)
            {
                "text": "What is the output of: [x for x in range(5) if x % 2 == 0]?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Medium",
                "correct_answer": "B",
                "option_a": "[1, 3]",
                "option_b": "[0, 2, 4]",
                "option_c": "[0, 1, 2, 3, 4]",
                "option_d": "[2, 4]"
            },
            {
                "text": "What does the following code output?\nmy_dict = {'a': 1, 'b': 2}\nprint(my_dict.get('c', 0))",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Medium",
                "correct_answer": "A",
                "option_a": "0",
                "option_b": "None",
                "option_c": "KeyError",
                "option_d": "c"
            },
            {
                "text": "What is the output of: ' '.join(['Hello', 'World'])?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Medium",
                "correct_answer": "C",
                "option_a": "HelloWorld",
                "option_b": "Hello,World",
                "option_c": "Hello World",
                "option_d": "['Hello', 'World']"
            },
            {
                "text": "Which method is used to add an item to the end of a list?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Medium",
                "correct_answer": "A",
                "option_a": "append()",
                "option_b": "insert()",
                "option_c": "add()",
                "option_d": "push()"
            },
            # TECHNICAL - PYTHON (Hard)
            {
                "text": "What is the output of:\narr = [1, 2, 3]\narr[1:2] = [10, 20]\nprint(arr)?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Hard",
                "correct_answer": "A",
                "option_a": "[1, 10, 20, 3]",
                "option_b": "[1, 2, 10, 20, 3]",
                "option_c": "[1, 2, 3]",
                "option_d": "[10, 20, 3]"
            },
            {
                "text": "What is the time complexity of finding an element in a dictionary?",
                "domain": "Technical",
                "topic": "Python",
                "difficulty": "Hard",
                "correct_answer": "A",
                "option_a": "O(1)",
                "option_b": "O(n)",
                "option_c": "O(log n)",
                "option_d": "O(n log n)"
            },
            # TECHNICAL - DATA STRUCTURES (Easy)
            {
                "text": "Which data structure follows LIFO (Last In First Out) principle?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "Queue",
                "option_b": "Stack",
                "option_c": "Array",
                "option_d": "Linked List"
            },
            {
                "text": "Which data structure follows FIFO (First In First Out) principle?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Easy",
                "correct_answer": "A",
                "option_a": "Queue",
                "option_b": "Stack",
                "option_c": "Array",
                "option_d": "Tree"
            },
            {
                "text": "What is the time complexity of accessing an element by index in an array?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Easy",
                "correct_answer": "A",
                "option_a": "O(1)",
                "option_b": "O(n)",
                "option_c": "O(log n)",
                "option_d": "O(n log n)"
            },
            # TECHNICAL - DATA STRUCTURES (Medium)
            {
                "text": "What is the time complexity of searching in a binary search tree (balanced)?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Medium",
                "correct_answer": "C",
                "option_a": "O(1)",
                "option_b": "O(n)",
                "option_c": "O(log n)",
                "option_d": "O(n log n)"
            },
            {
                "text": "In a binary tree, how many nodes are there at level 3 (assuming root is level 0)?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Medium",
                "correct_answer": "C",
                "option_a": "4",
                "option_b": "6",
                "option_c": "8",
                "option_d": "16"
            },
            {
                "text": "What is the worst-case time complexity of Quick Sort?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Medium",
                "correct_answer": "B",
                "option_a": "O(n)",
                "option_b": "O(n²)",
                "option_c": "O(n log n)",
                "option_d": "O(log n)"
            },
            # TECHNICAL - DATA STRUCTURES (Hard)
            {
                "text": "What is the space complexity of Merge Sort?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Hard",
                "correct_answer": "B",
                "option_a": "O(1)",
                "option_b": "O(n)",
                "option_c": "O(log n)",
                "option_d": "O(n log n)"
            },
            {
                "text": "In a hash table with chaining, what is the average time complexity for search?",
                "domain": "Technical",
                "topic": "Data Structures",
                "difficulty": "Hard",
                "correct_answer": "A",
                "option_a": "O(1)",
                "option_b": "O(n)",
                "option_c": "O(log n)",
                "option_d": "O(n²)"
            },
            # TECHNICAL - ALGORITHMS (Easy)
            {
                "text": "Which algorithm is used to find the shortest path in an unweighted graph?",
                "domain": "Technical",
                "topic": "Algorithms",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "Dijkstra",
                "option_b": "BFS",
                "option_c": "DFS",
                "option_d": "A*"
            },
            {
                "text": "What is the time complexity of linear search?",
                "domain": "Technical",
                "topic": "Algorithms",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "O(1)",
                "option_b": "O(n)",
                "option_c": "O(log n)",
                "option_d": "O(n²)"
            },
            # TECHNICAL - ALGORITHMS (Medium)
            {
                "text": "What is the time complexity of binary search?",
                "domain": "Technical",
                "topic": "Algorithms",
                "difficulty": "Medium",
                "correct_answer": "C",
                "option_a": "O(1)",
                "option_b": "O(n)",
                "option_c": "O(log n)",
                "option_d": "O(n log n)"
            },
            {
                "text": "Which sorting algorithm has the best average time complexity?",
                "domain": "Technical",
                "topic": "Algorithms",
                "difficulty": "Medium",
                "correct_answer": "C",
                "option_a": "Bubble Sort",
                "option_b": "Selection Sort",
                "option_c": "Merge Sort",
                "option_d": "Insertion Sort"
            },
            # TECHNICAL - DATABASE (Easy)
            {
                "text": "What does SQL stand for?",
                "domain": "Technical",
                "topic": "Database",
                "difficulty": "Easy",
                "correct_answer": "A",
                "option_a": "Structured Query Language",
                "option_b": "Simple Query Language",
                "option_c": "Standard Query Language",
                "option_d": "Sequential Query Language"
            },
            {
                "text": "Which SQL command is used to retrieve data from a database?",
                "domain": "Technical",
                "topic": "Database",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "UPDATE",
                "option_b": "SELECT",
                "option_c": "INSERT",
                "option_d": "DELETE"
            },
            # TECHNICAL - DATABASE (Medium)
            {
                "text": "What is the purpose of an index in a database?",
                "domain": "Technical",
                "topic": "Database",
                "difficulty": "Medium",
                "correct_answer": "A",
                "option_a": "Improve query performance",
                "option_b": "Store backup data",
                "option_c": "Enforce data integrity",
                "option_d": "Encrypt data"
            },
            {
                "text": "What is ACID in database context?",
                "domain": "Technical",
                "topic": "Database",
                "difficulty": "Medium",
                "correct_answer": "D",
                "option_a": "A language for databases",
                "option_b": "A type of database",
                "option_c": "A query optimization technique",
                "option_d": "Transaction properties"
            },
            # TECHNICAL - WEB DEVELOPMENT (Easy)
            {
                "text": "What does HTML stand for?",
                "domain": "Technical",
                "topic": "Web Development",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "Hypertext Markup Link",
                "option_b": "Hypertext Markup Language",
                "option_c": "Hypertext Markdown Language",
                "option_d": "Hyperlink Text Markup Language"
            },
            {
                "text": "Which HTTP method is used to retrieve data?",
                "domain": "Technical",
                "topic": "Web Development",
                "difficulty": "Easy",
                "correct_answer": "A",
                "option_a": "GET",
                "option_b": "POST",
                "option_c": "PUT",
                "option_d": "DELETE"
            },
            # TECHNICAL - WEB DEVELOPMENT (Medium)
            {
                "text": "What does CSS stand for?",
                "domain": "Technical",
                "topic": "Web Development",
                "difficulty": "Easy",
                "correct_answer": "B",
                "option_a": "Computer Style Sheets",
                "option_b": "Cascading Style Sheets",
                "option_c": "Creative Style Sheets",
                "option_d": "Colorful Style Sheets"
            },
            {
                "text": "What is the purpose of REST API?",
                "domain": "Technical",
                "topic": "Web Development",
                "difficulty": "Medium",
                "correct_answer": "A",
                "option_a": "Enable communication between client and server",
                "option_b": "Store data in browser",
                "option_c": "Style web pages",
                "option_d": "Validate HTML"
            },
            # TECHNICAL - OPERATING SYSTEMS (Easy)
            {
                "text": "What is the main function of an operating system?",
                "domain": "Technical",
                "topic": "Operating Systems",
                "difficulty": "Easy",
                "correct_answer": "C",
                "option_a": "Run applications only",
                "option_b": "Store data",
                "option_c": "Manage hardware and software resources",
                "option_d": "Connect to internet"
            },
            {
                "text": "What does CPU stand for?",
                "domain": "Technical",
                "topic": "Operating Systems",
                "difficulty": "Easy",
                "correct_answer": "A",
                "option_a": "Central Processing Unit",
                "option_b": "Computer Processing Unit",
                "option_c": "Central Program Unit",
                "option_d": "Computer Program Unit"
            },
        ]
        
        # Create question objects
        for q_data in questions_data:
            question = Question(**q_data)
            db.add(question)
        
        db.commit()
        print(f"Successfully loaded {len(questions_data)} questions into database.")
        
    except Exception as e:
        db.rollback()
        print(f"Error loading questions: {e}")
        raise
    finally:
        db.close()


def init_database():
    """Initialize database: create tables and load questions."""
    create_tables()
    load_questions()


if __name__ == "__main__":
    init_database()

