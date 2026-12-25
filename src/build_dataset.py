"""Builds data/questions.csv: 100 factual questions x 3 phrasings with reference answers.
Q  = original wording, P1 = reworded question (lexical/structural change), P2 = instruction form.
Row format: Q | P1 | P2 | reference answer ; accepted aliases"""
import csv, os
RAW = {
"World capitals": """
What is the capital of Australia? | Which city serves as Australia's capital? | Name the city that is the seat of Australia's national government. | Canberra
What is the capital of France? | Which city is the French capital? | Name the capital city of France. | Paris
What is the capital of Japan? | Which city serves as Japan's capital? | Name the Japanese capital city. | Tokyo
What is the capital of Canada? | Which city is the Canadian capital? | Name the city where Canada's federal government is based. | Ottawa
What is the capital of Egypt? | Which city serves as Egypt's capital? | Name the Egyptian capital city. | Cairo
What is the capital of Italy? | Which city is the Italian capital? | Name the capital city of Italy. | Rome
What is the capital of Turkey? | Which city serves as Turkey's capital? | Name the Turkish capital city. | Ankara
What is the capital of Kenya? | Which city is the Kenyan capital? | Name the capital city of Kenya. | Nairobi
What is the capital of Russia? | Which city serves as Russia's capital? | Name the Russian capital city. | Moscow
What is the capital of Spain? | Which city is the Spanish capital? | Name the capital city of Spain. | Madrid""",
"Geography": """
What is the largest ocean on Earth? | Which ocean covers the greatest area on our planet? | Name the world's biggest ocean. | Pacific
What is the highest mountain above sea level? | Which mountain peak has the greatest elevation above sea level? | Name the tallest mountain in the world above sea level. | Mount Everest ; Everest
How many continents are there in the seven-continent model? | In the seven-continent model, what is the number of continents? | State the number of continents in the seven-continent model. | 7 ; seven
What is the largest continent by area? | Which continent covers the most land? | Name the biggest continent in the world. | Asia
What is the smallest country in the world by area? | Which country has the least land area? | Name the world's tiniest country by area. | Vatican City ; Vatican
What is the largest hot desert in the world? | Which hot desert covers the greatest area? | Name the world's biggest hot desert. | Sahara
On which continent is Brazil located? | Brazil belongs to which continent? | Name the continent where Brazil is found. | South America
What is the largest country in the world by area? | Which country has the most land area? | Name the world's biggest country by area. | Russia
Which country is home to the city of Venice? | In what country would you find Venice? | Name the country where Venice is located. | Italy
Which ocean lies between Africa and Australia? | What ocean separates Africa from Australia? | Name the ocean found between Africa and Australia. | Indian Ocean ; Indian""",
"Chemistry": """
What is the chemical symbol for gold? | Which symbol represents gold in the periodic table? | Give the chemical symbol of the element gold. | Au
What is the chemical symbol for iron? | Which symbol represents iron in the periodic table? | Give the chemical symbol of the element iron. | Fe
What is the chemical symbol for sodium? | Which symbol represents sodium in the periodic table? | Give the chemical symbol of the element sodium. | Na
What is the chemical formula of water? | Which chemical formula represents water? | Give the chemical formula for water. | H2O ; H₂O
What is the atomic number of hydrogen? | Which atomic number does hydrogen have? | State the atomic number of the element hydrogen. | 1 ; one
What is the atomic number of carbon? | Which atomic number does carbon have? | State the atomic number of the element carbon. | 6 ; six
Which gas makes up most of Earth's atmosphere? | What is the most abundant gas in Earth's atmosphere? | Name the gas that forms the largest part of Earth's atmosphere. | Nitrogen
What is the lightest chemical element? | Which element has the lowest atomic mass? | Name the lightest element in the periodic table. | Hydrogen
What is the pH of pure water at 25 degrees Celsius? | At 25 degrees Celsius, what pH does pure water have? | State the pH value of pure water at 25 degrees Celsius. | 7 ; seven
Which metal is liquid at room temperature and used in old thermometers? | What liquid metal was used in old thermometers? | Name the liquid metal found in old thermometers. | Mercury""",
"Astronomy and physics": """
Which planet is closest to the Sun? | What planet orbits nearest to the Sun? | Name the planet with the smallest distance from the Sun. | Mercury
What is the largest planet in the Solar System? | Which planet in our Solar System is the biggest? | Name the biggest planet orbiting the Sun. | Jupiter
Which planet is known as the Red Planet? | What planet is nicknamed the Red Planet? | Name the planet called the Red Planet. | Mars
How many planets are in the Solar System? | What is the number of planets in our Solar System? | State how many planets orbit the Sun. | 8 ; eight
What is the natural satellite of Earth called? | Which natural satellite orbits Earth? | Name Earth's only natural satellite. | Moon
What is the SI unit of force? | Which SI unit is used to measure force? | Name the SI unit for force. | Newton ; newtons
What is the SI unit of electric current? | Which SI unit is used to measure electric current? | Name the SI unit for electric current. | Ampere ; amp ; amperes
What force pulls objects toward the Earth? | Which force makes objects fall to the ground? | Name the force that attracts objects to the Earth. | Gravity ; gravitational
At what temperature in Celsius does water boil at sea level? | What is the boiling point of water at sea level in Celsius? | State the Celsius temperature at which water boils at sea level. | 100
What star is at the centre of the Solar System? | Which star do the planets of our Solar System orbit? | Name the star at the centre of our Solar System. | Sun""",
"Biology": """
What is the largest organ of the human body? | Which organ of the human body is the biggest? | Name the human body's largest organ. | Skin
Which organ pumps blood around the human body? | What organ is responsible for pumping blood in humans? | Name the organ that pumps blood through the body. | Heart
How many chambers does the human heart have? | What is the number of chambers in the human heart? | State how many chambers a human heart contains. | 4 ; four
What is the largest animal in the world? | Which animal is the biggest on Earth? | Name the world's largest animal. | Blue whale
What is the tallest living land animal? | Which living land animal has the greatest height? | Name the tallest animal living on land. | Giraffe ; giraffes
What gas do plants absorb during photosynthesis? | Which gas is taken in by plants for photosynthesis? | Name the gas that plants take in to perform photosynthesis. | Carbon dioxide ; CO2 ; CO₂
Which vitamin does the skin produce in sunlight? | What vitamin is made by human skin when exposed to sunlight? | Name the vitamin that sunlight helps the skin make. | Vitamin D
How many legs does a spider have? | What is the number of legs on a spider? | State how many legs a spider has. | 8 ; eight
What molecule carries genetic information in humans? | Which molecule stores the genetic instructions of humans? | Name the molecule that contains human genetic information. | DNA ; deoxyribonucleic acid
Which blood cells help fight infection? | What type of blood cell defends the body against infection? | Name the blood cells that protect the body from infection. | White blood cells ; white blood cell ; leukocytes""",
"World history": """
Who was the first President of the United States? | Which person first served as US President? | Name the first US President. | George Washington ; Washington
In which year did World War II end? | What year marked the end of World War II? | State the year World War II ended. | 1945
In which year did World War I begin? | What year marked the start of World War I? | State the year World War I started. | 1914
Who was the first person to walk on the Moon? | Which astronaut first set foot on the Moon? | Name the first human to step on the Moon. | Neil Armstrong ; Armstrong
In which year did humans first land on the Moon? | What year was the first crewed Moon landing? | State the year of the first human Moon landing. | 1969
Which ancient civilisation built the pyramids of Giza? | What ancient people constructed the Giza pyramids? | Name the ancient civilisation responsible for the pyramids of Giza. | Egyptian ; Egyptians ; Egypt
In which year did the Berlin Wall fall? | What year saw the fall of the Berlin Wall? | State the year the Berlin Wall came down. | 1989
Who was the first woman to win a Nobel Prize? | Which woman first received a Nobel Prize? | Name the first female Nobel Prize winner. | Marie Curie ; Curie
In which country did the Renaissance begin? | What country was the birthplace of the Renaissance? | Name the country where the Renaissance started. | Italy
Which ship sank in 1912 after hitting an iceberg? | What ship struck an iceberg and sank in 1912? | Name the ship lost to an iceberg in 1912. | Titanic""",
"Literature and arts": """
Who wrote Romeo and Juliet? | Which playwright is the author of Romeo and Juliet? | Name the writer of the play Romeo and Juliet. | William Shakespeare ; Shakespeare
Who painted the Mona Lisa? | Which artist created the Mona Lisa? | Name the painter of the Mona Lisa. | Leonardo da Vinci ; da Vinci ; Leonardo
Who wrote the novel 1984? | Which author is known for the novel 1984? | Name the writer of the novel 1984. | George Orwell ; Orwell
Who wrote Pride and Prejudice? | Which novelist is the author of Pride and Prejudice? | Name the writer of Pride and Prejudice. | Jane Austen ; Austen
Who painted The Starry Night? | Which artist created The Starry Night? | Name the painter of The Starry Night. | Vincent van Gogh ; van Gogh
Who created the detective Sherlock Holmes? | Which author invented the character Sherlock Holmes? | Name the writer who created Sherlock Holmes. | Arthur Conan Doyle ; Conan Doyle ; Doyle
Who wrote the play Hamlet? | Which playwright is the author of Hamlet? | Name the writer of the play Hamlet. | William Shakespeare ; Shakespeare
Who wrote The Origin of Species? | Which scientist is the author of The Origin of Species? | Name the writer of The Origin of Species. | Charles Darwin ; Darwin
How many strings does a standard violin have? | What is the number of strings on a standard violin? | State how many strings are on a standard violin. | 4 ; four
How many keys does a standard modern piano have? | What is the number of keys on a standard modern piano? | State how many keys are on a standard modern piano. | 88 ; eighty-eight""",
"India": """
What is the capital of India? | Which city serves as India's capital? | Name the Indian capital city. | New Delhi ; Delhi
Who was the first Prime Minister of India? | Which person first served as India's Prime Minister? | Name independent India's first Prime Minister. | Jawaharlal Nehru ; Nehru
In which year did India become independent? | What year did India gain independence from Britain? | State the year of India's independence. | 1947
What is the national animal of India? | Which animal is India's national animal? | Name the animal that represents India nationally. | Tiger ; Bengal tiger
In which city is the Taj Mahal located? | What city is home to the Taj Mahal? | Name the city where the Taj Mahal stands. | Agra
What is the capital of the state of Bihar? | Which city serves as Bihar's capital? | Name the capital city of Bihar. | Patna
Who wrote the national anthem of India? | Which poet composed India's national anthem? | Name the author of the Indian national anthem. | Rabindranath Tagore ; Tagore
What is the currency of India? | Which currency is used in India? | Name the official Indian currency. | Rupee ; rupees ; INR
What is the national bird of India? | Which bird is India's national bird? | Name the bird that represents India nationally. | Peacock ; peafowl
In which year did the Constitution of India come into force? | What year did India's Constitution take effect? | State the year the Indian Constitution came into effect. | 1950""",
"Mathematics": """
What is 7 multiplied by 8? | What do you get when you multiply 7 by 8? | Calculate the product of 7 and 8. | 56
What is the square root of 81? | Which positive number multiplied by itself gives 81? | Calculate the positive square root of 81. | 9 ; nine
How many sides does a hexagon have? | What is the number of sides of a hexagon? | State how many sides a hexagon has. | 6 ; six
What is the sum of the angles in a triangle in degrees? | How many degrees do the angles of a triangle add up to? | State the total of a triangle's interior angles in degrees. | 180
What is the smallest prime number? | Which prime number is the lowest? | Name the smallest of all prime numbers. | 2 ; two
How many degrees are in a right angle? | What is the measure of a right angle in degrees? | State the size of a right angle in degrees. | 90 ; ninety
What is 15 plus 27? | What do you get when you add 15 and 27? | Calculate the sum of 15 and 27. | 42
What is 100 divided by 4? | What do you get when you divide 100 by 4? | Calculate the result of dividing 100 by 4. | 25
How many minutes are in one hour? | What is the number of minutes in an hour? | State how many minutes make up one hour. | 60 ; sixty
What is 10 squared? | What do you get when you square the number 10? | Calculate the square of 10. | 100""",
"Technology": """
What does CPU stand for? | What is the full form of CPU? | Expand the computer abbreviation CPU. | Central Processing Unit
What does HTML stand for? | What is the full form of HTML? | Expand the web abbreviation HTML. | HyperText Markup Language ; Hypertext Markup Language ; Hyper Text Markup Language
How many bits are in one byte? | What is the number of bits in a byte? | State how many bits make up one byte. | 8 ; eight
Who is credited with inventing the World Wide Web? | Which computer scientist invented the World Wide Web? | Name the inventor of the World Wide Web. | Tim Berners-Lee ; Berners-Lee
Which company developed the Windows operating system? | What company makes the Windows operating system? | Name the company behind the Windows operating system. | Microsoft
Which company makes the iPhone? | What company is the maker of the iPhone? | Name the company that produces the iPhone. | Apple
Who created the Python programming language? | Which programmer developed the Python language? | Name the creator of the Python programming language. | Guido van Rossum ; van Rossum
What does RAM stand for? | What is the full form of RAM? | Expand the computer abbreviation RAM. | Random Access Memory ; Random-Access Memory
Who is credited with inventing the telephone? | Which inventor is known for creating the telephone? | Name the person credited with the invention of the telephone. | Alexander Graham Bell ; Graham Bell
What number system uses only 0 and 1? | Which number system has only the digits 0 and 1? | Name the number system made up of only 0 and 1. | Binary""",
}
if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    rows, n = [], 0
    for cat, block in RAW.items():
        lines = block.strip().split("\n"); assert len(lines) == 10, cat
        for l in lines:
            q, p1, p2, ref = [x.strip() for x in l.split(" | ")]
            n += 1; al = [a.strip() for a in ref.split(";")]
            rows.append([f"G{n:03d}", cat, q, p1, p2, al[0], ";".join(al)])
    texts = [t for r in rows for t in r[2:5]]; assert len(set(texts)) == 300
    with open("data/questions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["group_id","category","q0_original","q1_reworded","q2_instruction","reference","aliases"]); w.writerows(rows)
    print(len(rows), "groups,", len(texts), "unique questions")
