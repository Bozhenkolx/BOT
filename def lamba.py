# def test_function():
#     # pass
#     print("Hello", end="")
#     print("!")
# test_function()
#
# def test_function(word):
#
#     print(word, end="")
#     print("!")
#
# test_function("Hi")
# test_function(2)
# test_function(7.8)

# def summa (a, b):
#     res = a + b
#     print('Result:',res)
#
#
# summa('Hi', '!')
# summa(5,2)

# def summa (a, b):
#     res = a + b
#     return res
#
#
# res = summa('Hi', '!')
# res = summa(5,2)
# print(res)

# def summa (a, b):
#     return a + b
#
#
# res = summa(5, 7)
#
# print(res)
# print(summa('Hi', '!'))

# nums1 = [8, 2, 3, 5, 6, 0.1]
#
# min = nums1[0]
# for elem in nums1:
#     if elem < min:
#         min = elem
#
# print(min)

def minimal(l):
    min_number = l[0]
    for elem in l:
        if elem < min_number:
            min_number = elem
    return min_number

nums1 = [8, 2, 3, 5, 6, 0.4]
min1 = minimal(nums1)


nums2 = [0.8, 1.3]
min2 = minimal(nums2)

if min1 < min2:
    print(min1)
else:
    print(min2)