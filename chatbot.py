def chatbot_reply(question):
    q = question.lower()
    if "phishing" in q:
        return ("Phishing ek fraud email hota hai jo aapki personal information "
                "(password, bank details) churne ki koshish karta hai. Safety tips: "
                "1) Kabhi suspicious links par click na karein. "
                "2) Sender ka email address dhyan se check karein. "
                "3) Bank/company kabhi password email mein nahi maangti. "
                "4) Urgent language ('act now', 'account suspended') par shak karein.")
    if "spam" in q and ("kya" in q or "what" in q):
        return ("Spam unwanted emails hote hain jo bulk mein bheje jaate hain - "
                "jaise advertisements, lottery scams, fake prizes. Hamara AI system "
                "Machine Learning se inhe real-time detect karta hai.")
    if "risk score" in q or "score" in q:
        return ("Spam Risk Score 0-100 ka score hai jo batata hai email kitna khatarnak hai. "
                "Isme ML prediction (60%), phishing keywords aur URL scanning (40%) shamil hain. "
                "70+ = HIGH risk, 40-70 = MEDIUM, 40 se kam = LOW.")
    if "url" in q or "link" in q:
        return ("URL Scanner email ke andar ke saare links check karta hai: "
                "suspicious TLDs (.tk, .xyz), URL shorteners (bit.ly), raw IP addresses, "
                "aur zyada hyphens. Risky links mile to email par click na karein!")
    if "blacklist" in q:
        return ("Blacklist mein un senders/emails ko daalein jinhe aap hamesha block karna "
                "chahte hain. Blacklisted sender ka email automatically HIGH risk flag ho jayega.")
    if "whitelist" in q:
        return ("Whitelist mein trusted senders daalein. Unke emails kabhi spam flag nahi "
                "honge aur sender reputation TRUSTED dikhega.")
    if "gmail" in q or "integration" in q:
        return ("Gmail Integration ke liye: 1) Google Account > Security > 2-Step "
                "Verification on karein. 2) App Password generate karein. 3) Gmail "
                "Integration page par apna email aur app password daalkar emails fetch karein.")
    if "password" in q and ("forgot" in q or "bhool" in q):
        return ("Forgot Password page par apni registered email daalein aur naya password "
                "set karein. Security ke liye strong password use karein.")
    if "hello" in q or "hi" in q or "namaste" in q:
        return ("Namaste! Main aapka AI Email Safety Chatbot hoon. Aap mujhse phishing, "
                "spam, risk score, URL scanner, Gmail integration ke baare mein poochh sakte hain!")
    return ("Main AI Email Safety Chatbot hoon! Aap mujhse ye poochh sakte hain: "
            "spam kya hai, phishing detection, spam risk score, URL scanner, blacklist/whitelist, "
            "Gmail integration, forgot password.")