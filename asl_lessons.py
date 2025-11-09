ASL_CONTENT = {
    "alphabet": {
        "A": "Form a fist with your thumb resting on the side of your hand. Keep all fingers together and your thumb pointing up. Hold your hand steady with palm facing sideways.",
        "B": "Hold your hand flat with all fingers together and extended straight up. Tuck your thumb across your palm. Your palm should face forward.",
        "C": "Curve your fingers and thumb to form a 'C' shape, as if holding a cup. Keep your fingers slightly apart and your palm facing forward.",
        "D": "Touch your thumb to your middle, ring, and pinky fingers. Extend your index finger straight up. Keep your palm facing forward.",
        "E": "Curl all fingers down so fingertips touch your palm. Rest your thumb across your bent fingers. Palm faces forward.",
        "F": "Make a circle with your thumb and index finger. Extend your other three fingers straight up and spread them slightly.",
        "G": "Point your index finger sideways (like a gun). Keep your other fingers curled into your palm. Palm faces forward.",
        "H": "Extend your index and middle fingers sideways together. Curl your other fingers into your palm. Palm faces forward.",
        "I": "Make a fist and raise your pinky finger straight up. Keep your other fingers curled tightly. Palm faces forward.",
        "J": "Make an 'I' handshape, then draw a 'J' in the air with your pinky finger. Move your hand down and curve to the left.",
        "K": "Make a 'V' shape with your index and middle fingers. Put your thumb between them at the base. Palm faces forward.",
        "L": "Make an 'L' shape with your thumb and index finger. Keep your other fingers closed. Palm faces forward.",
        "M": "Place three fingers (index, middle, ring) over your extended thumb. Keep your pinky closed. Palm faces forward.",
        "N": "Place two fingers (index, middle) over your extended thumb. Keep your other fingers closed. Palm faces forward.",
        "O": "Touch all fingertips together to make an 'O' shape, like holding a small ball. Keep your fingers rounded.",
        "P": "Make a 'K' handshape but point it downward instead of sideways. Your index finger points at the floor.",
        "Q": "Make a 'G' handshape but point it downward. Your index finger points at the floor. Palm faces down.",
        "R": "Cross your index and middle fingers. Keep your other fingers curled into your palm. Palm faces forward.",
        "S": "Make a fist with your thumb wrapped over your fingers, not tucked inside. Palm faces forward.",
        "T": "Tuck your thumb between your index and middle finger while making a fist. Palm faces forward.",
        "U": "Extend your index and middle fingers together upward. Curl your other fingers into your palm.",
        "V": "Make a 'peace sign' with your index and middle fingers spread apart. Curl other fingers into palm.",
        "W": "Extend three fingers (index, middle, ring) spread apart. Keep your pinky and thumb closed.",
        "X": "Curve your index finger into a hook shape. Keep your other fingers curled into a fist.",
        "Y": "Make a fist but extend your thumb and pinky finger outward (like 'hang loose'). Palm faces forward.",
        "Z": "Make a 'Z' shape in the air with your index finger. Move your finger across, down, and across."
    },
    "numbers": {
        "0": "Make a circle with your thumb and fingers, like showing 'zero'. Keep your fingers rounded and touching.",
        "1": "Extend your index finger straight up. Curl all other fingers into your fist. Palm faces forward.",
        "2": "Extend your index and middle fingers straight up. Keep them together. Curl other fingers into palm.",
        "3": "Extend your thumb, index, and middle fingers upward (like a '3'). Curl your ring and pinky fingers.",
        "4": "Extend all four fingers up. Keep them together. Tuck your thumb into your palm.",
        "5": "Spread all five fingers open wide. Keep them separated. Palm faces forward.",
        "6": "Touch your thumb to your pinky finger. Extend your other three fingers upward. Palm faces forward.",
        "7": "Touch your thumb to your ring finger. Extend your other three fingers upward. Palm faces forward.",
        "8": "Touch your thumb to your middle finger. Extend your other three fingers upward. Palm faces forward.",
        "9": "Touch your thumb to your index finger. Extend your other three fingers upward. Palm faces forward.",
        "10": "Make a fist and shake it slightly side to side (like 'all done'). Palm faces forward."
    },
    "common_phrases": {
        "Hello": "Wave your hand side to side near your forehead with palm forward. Move your hand from temple forward.",
        "Thank you": "Touch your fingertips to your lips, then move your hand forward and down in an arc. Smile!",
        "Please": "Rub your chest in a circular motion with a flat hand. Move your hand clockwise. Look friendly.",
        "Sorry": "Make a fist and rub it in a circle on your chest. Show a regretful expression. Move clockwise.",
        "Yes": "Nod your head while moving a fist up and down slightly. Use a firm, positive motion. Palm faces forward.",
        "No": "Shake your head while moving index fingers side to side. Hold hands up near shoulders. Look firm.",
        "Love": "Cross your arms over your chest in a hugging motion. Show a warm expression. Squeeze gently.",
        "Help": "Place one fist on an open palm, then lift it up. Look like you're asking for assistance. Palm up."
    }
}

def get_lesson(category):
    """Get lesson content"""
    return ASL_CONTENT.get(category, {})