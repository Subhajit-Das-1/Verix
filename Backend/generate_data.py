import csv
import random

# Define categories and weights
fear_signals = ['Low', 'Medium', 'High']
misinfo_risks = ['Low', 'Medium', 'High']
claim_types = ['Unverified Claim', 'Misleading', 'Fake News', 'Opinion', 'Satire', 'Factual', 'Rumor']
political_biases = ['Pro-BJP', 'Anti-BJP', 'Pro-Congress', 'Anti-Congress', 'Pro-Regional', 'Neutral', 'Unclear']
languages = ['Hinglish', 'Banglish']

# Template texts for each category
templates = {
    'lockdown_rumor': ["Kal lockdown hoga", "Lockdown lagne wala hai", "Emergency announced", "Curfew lag gaya", "Section 144 laga diya"],
    'political_attack': ["{party} ne kuch nahi kiya", "{party} chor hai", "{party} ne desh ko lut liya", "{leader} jhooth bolte hain"],
    'scheme_rumor': ["{scheme} mein {amount} rupees milega", "Government ne {scheme} launch kiya", "Free {item} milne wala hai"],
    'communal': ["{community} ko {action} kiya ja raha hai", "{community} ne {place} mein attack kiya", "{leader} ne {community} ka apman kiya"],
    'health_scare': ["Naya virus aaya", "COVID ka naya variant", "Dangerous disease fail rahi hai", "Hospital full ho gaye"],
    'election': ["{party} jeetegi", "{party} ne jhutha vada kiya", "{candidate} kaam karega", "Election mein dhanda hua"],
    'personal': ["Aaj {activity} kar raha hoon", "Kal {place} ja raha hoon", "{food} kha raha hoon", "Maza aa raha hai"],
    'economic': ["Petrol price {change} hoga", "Inflation badh rahi hai", "GDP {growth} hui", "Stock market {movement}"],
    'crime': ["{place} mein {crime} hua", "Police ne {accused} pakda", "{amount} ki loot", "Encounter hua"],
    'conspiracy': ["Foreign powers ne plot kiya", "Deep state ka kaam hai", "Media paid news kar rahi", "Hidden agenda hai"]
}

# Helper to generate risk score
def calculate_risk_score(fear, misinfo, claim_type):
    fear_weight = {'Low': 0.1, 'Medium': 0.5, 'High': 0.9}[fear]
    misinfo_weight = {'Low': 0.1, 'Medium': 0.5, 'High': 0.9}[misinfo]
    
    claim_weights = {
        'Factual': 0.1, 'Opinion': 0.3, 'Satire': 0.3,
        'Rumor': 0.6, 'Unverified Claim': 0.7, 'Misleading': 0.8, 'Fake News': 0.9
    }
    claim_weight = claim_weights.get(claim_type, 0.5)
    
    risk = (fear_weight * 0.4) + (misinfo_weight * 0.4) + (claim_weight * 0.2)
    return round(risk, 2)

# Generate 500 entries
data = []

# Weighted distribution to create realistic dataset
for i in range(500):
    # Bias towards realistic distribution (more low/medium risk)
    rand = random.random()
    
    if rand < 0.5:  # Low to medium risk
        fear = random.choices(fear_signals, weights=[0.6, 0.3, 0.1])[0]
        misinfo = random.choices(misinfo_risks, weights=[0.5, 0.4, 0.1])[0]
    elif rand < 0.8:  # Medium to high risk
        fear = random.choices(fear_signals, weights=[0.2, 0.5, 0.3])[0]
        misinfo = random.choices(misinfo_risks, weights=[0.2, 0.5, 0.3])[0]
    else:  # High risk
        fear = random.choices(fear_signals, weights=[0.1, 0.3, 0.6])[0]
        misinfo = random.choices(misinfo_risks, weights=[0.1, 0.3, 0.6])[0]
    
    claim_type = random.choices(
        claim_types,
        weights=[0.2, 0.15, 0.1, 0.25, 0.05, 0.15, 0.1]
    )[0]
    
    political_bias = random.choices(
        political_biases,
        weights=[0.15, 0.15, 0.1, 0.1, 0.1, 0.25, 0.15]
    )[0]
    
    language = random.choice(languages)
    risk_score = calculate_risk_score(fear, misinfo, claim_type)
    
    # Generate text based on category
    category = random.choice(list(templates.keys()))
    template = random.choice(templates[category])
    
    # Fill template placeholders
    parties = {
        'Pro-BJP': 'BJP', 'Anti-BJP': 'BJP', 'Pro-Congress': 'Congress', 
        'Anti-Congress': 'Congress', 'Pro-Regional': random.choice(['TMC', 'AAP', 'SP', 'BSP']),
        'Neutral': random.choice(['BJP', 'Congress', 'TMC', 'AAP']), 'Unclear': random.choice(['government', 'netas'])
    }
    
    party = parties.get(political_bias, random.choice(['BJP', 'Congress', 'TMC', 'AAP']))
    leaders = {'Pro-BJP': 'Modi', 'Anti-BJP': 'Modi', 'Pro-Congress': 'Rahul', 'Anti-Congress': 'Rahul'}
    leader = leaders.get(political_bias, random.choice(['Modiji', 'Rahul Gandhi', 'Mamata', 'Kejriwal']))
    
    schemes = ['PM Kisan', 'Ayushman', 'Ration', 'Pension', 'Free gas cylinder']
    amounts = ['500', '1000', '2000', '5000', '10000']
    communities = ['Hindu', 'Muslim', 'Sikh', 'Christian']
    actions = ['attack', 'harass', 'forcefully convert', 'evict']
    places = ['Delhi', 'Mumbai', 'UP', 'Bengal', 'Gujarat']
    activities = ['gym', 'khana', 'shopping', 'rest', 'movie']
    foods = ['biryani', 'roti', 'dosa', 'chaat', 'pizza']
    changes = ['badhega', 'ghatega', 'stable rahega']
    growths = ['6%', '7%', '8%', 'negative']
    crimes = ['murder', 'robbery', 'theft', 'chain snatching']
    
    text = template.format(
        party=party, scheme=random.choice(schemes), amount=random.choice(amounts),
        item=random.choice(['mobile', 'laptop', 'bike', 'money']),
        community=random.choice(communities), action=random.choice(actions),
        place=random.choice(places), leader=leader, candidate=leader,
        activity=random.choice(activities), food=random.choice(foods),
        change=random.choice(changes), growth=random.choice(growths),
        movement=random.choice(['up', 'down']), crime=random.choice(crimes),
        accused=random.choice(['thief', 'murderer', 'gang'])
    )
    
    # Add language-specific flavor
    if language == 'Hinglish':
        text = text.replace('hai', 'hai').replace('raha', 'raha')
        if random.random() < 0.3:
            text += " yaar"
    else:  # Banglish
        text = text.replace('hai', 'ache').replace('raha', 'chhe')
        if random.random() < 0.3:
            text += " toh"
    
    # Generate explanation
    explanations = {
        'High': "Uses urgency language, creates panic",
        'Medium': "Moderately concerning, speculative",
        'Low': "Neutral personal statement"
    }
    
    misinfo_explain = {
        'High': "fabricated information",
        'Medium': "unverified claims",
        'Low': "verifiable content"
    }
    
    explanation = f"{explanations[fear]}, {misinfo_explain[misinfo]}"
    if claim_type == 'Unverified Claim':
        explanation += ", requires source verification"
    elif claim_type == 'Misleading':
        explanation += ", potentially misleading framing"
    elif claim_type == 'Fake News':
        explanation += ", completely fabricated"
    
    data.append([
        text, fear, misinfo, claim_type, political_bias, language, risk_score, explanation
    ])

# Save to CSV
with open('misinformation_dataset.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['text', 'fear_signal', 'misinformation_risk', 'claim_type', 'political_bias', 'language', 'risk_score', 'explanation'])
    writer.writerows(data)

print(f"Generated {len(data)} entries and saved to misinformation_dataset.csv")