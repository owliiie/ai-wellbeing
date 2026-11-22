participant_id = 1
phq8_score = 15

responses = [

"I've been feeling low.",
"I've been struggling with sleep."

]

participant = {

"id": participant_id,
"phq8_score": phq8_score,
"responses": responses

}

print(participant["id"])
print(participant["phq8_score"])
print(participant["responses"][1])
