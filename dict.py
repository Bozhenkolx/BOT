# # count = {4 : 3}
# # # print(count[4])
#
# country= {'code':'UA', 'name': 'Ukraine', 'population':'20'}
# # print(country['name'])
#
# # print(country.items())
#
# # for key, value in country.items():
# #     print(key, '_', value)
#
# # print(country.get('name'))
#
# # country.clear()
# # country.pop('name')
# # country.popitem()
# # country.popitem()
#
# # print(country.keys())
# # print(country.values())
# country["code"] = "RU"
# print(country)

persom = {'user_1':{
    "first_name":"John",
    "last_name":"Doe",
    "age":45,
    "address":("123 Main St.","city","New York","45"),
    "grades": {"math": 5}

},
"user_2":{
    "first_name":"John",
    "last_name":"Doe", }}
print(persom["user_1"]["address"][0])
print(persom["user_2"])
