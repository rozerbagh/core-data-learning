import json
# cost_center_file = open("data/cost_center.json", "r")
# cc_data = json.loads(cost_center_file.read())
# print(cc_data)
# cost_center_file.close()


"""Automatically closes the file after the block."""
with open("data/cost_center.json", "r") as file:
    content = file.read()
    context = json.loads(content)
    print(content)


