import fitz  # PyMuPDF
import json, os, sys, re

def extract_headlines_and_text(pdf_path):
    # Open the PDF file
    doc = fitz.open(pdf_path)
    
    headlines_and_text = []
    headlines_and_text_json = {}

    current_headline = None
    current_text = []

    pattern_prikaz = r"^Приказ"
    pattern_postanovlenie = r"^Постановление"

    pattern_glava1 = r"^Глава\d+"
    pattern_glava2 = r"^Глава\s*\d+"

    pattern_number = r"^\d+\.\s*\S+"
    
    pattern_number_avoid1 = r"^\d+\.+\d+\.+\d+"
    pattern_number_avoid2 = r"^\d+\.+\d+"

    # flags to avoid #
    statya = False
    glava = False
    inD = 0
    # Loop through each page in the PDF
    for page_num in range(doc.page_count):
        page = doc.load_page(page_num)
        
        # Extract the raw text as a dictionary with structure
        raw_structure = page.get_text("dict")

        # Loop through each block (text or image)
        for block in raw_structure["blocks"]:
            if block['type'] == 0:  # Only process text blocks
                # Loop through each line in the block
                for line in block["lines"]:
                    # Check if the line has spans (text fragments)
                    for span in line["spans"]:
                        text = span["text"]
                        # TODO: remove lines below
                        # print(text)
                        # print(headlines_and_text_json)
                        # print("================")
                        # if inD == 5:
                        #     sys.exit()
                        # inD += 1
                        
                        # If we find a headline (starts with "Статья" and is bold)
                        if text.startswith("Статья"):
                            # If there was previous headline content, store it
                            if current_headline and current_text:
                                headlines_and_text.append((current_headline, "\n".join(current_text)))
                                headlines_and_text_json[current_headline] = "\n".join(current_text)
                            
                            # Set the new headline and reset content
                            current_headline = text
                            current_text = []
                            statya = True
                        # elif statemnt if a headline starts with "Глава#. text" 
                        elif bool(re.match(pattern_glava1, text)) or bool(re.match(pattern_glava2, text)):
                            # If there was previous headline content, store it
                            if current_headline and current_text:
                                headlines_and_text.append((current_headline, "\n".join(current_text)))
                                headlines_and_text_json[current_headline] = "\n".join(current_text)
                            
                            # Set the new headline and reset content
                            current_headline = text
                            current_text = []
                            glava = True
                        # elif statement if a headline starts with "#. text"
                        elif (bool(re.match(pattern_number, text)) and 
                              not bool(re.match(pattern_number_avoid1, text)) and 
                              not bool(re.match(pattern_number_avoid2, text)) and 
                              not glava and 
                              not statya):
                            # If there was previous headline content, store it
                            if current_headline and current_text:
                                headlines_and_text.append((current_headline, "\n".join(current_text)))
                                headlines_and_text_json[current_headline] = "\n".join(current_text)
                            
                            # Set the new headline and reset content
                            current_headline = text
                            current_text = []
                        elif current_headline:  # If we are currently under a headline
                            current_text.append(text)
        
        # After looping through the page, store the last headline and its content
        # if current_headline and current_text:
            # headlines_and_text.append((current_headline, "\n".join(current_text)))
    return headlines_and_text, headlines_and_text_json

# Example usage
filenames = os.listdir("./norm_acty")

# check if saved folder exists if not create

if not os.path.exists("saved"):
    os.mkdir("saved")

initial_index = 1
for i in range(len(filenames)):
    pdf_path = "./norm_acty/" + filenames[i]  # Replace with the path to your PDF file
    print(f"Extracting headlines and text from {pdf_path}...")

    # check if file exists
    if not os.path.exists(pdf_path):
        print("File does not exist")
        exit()

    # check if pdf can be opened and read
    try:
        doc = fitz.open(pdf_path)
    except:
        print("File cannot be opened")
        exit()

    text, dic = extract_headlines_and_text(pdf_path)

    for key, value in dic.items():
        # if length of value is smaller than 10 skip
        if len(value) < 10:
            continue

        # save into folder saved/
        with open(f"saved/{initial_index}.txt", "w") as f:
            f.write(f"Заголовок: {key}\nТекст: {value}")
        initial_index += 1

    # diplsay all keys
    print(f"\nDisplaying all keys from the dictionary:")
    for key in dic.keys():
        print(key)

    print(f"In total {initial_index} files saved")

    # ask if i want to continue
    answer = input("Do you want to continue? (y/n): ")
    if answer == "n":
        break
    elif answer == "y":
        continue
    else:
        print("Invalid input")
        break
