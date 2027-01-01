s=open("data.py").read()
R=[
('"Is minus four squared','"Is minus four squared'),
('("Then the minus goes in front.", "−4² = −16")','("So minus four squared is minus sixteen.", "−4² = −16")'),
('("You only get plus sixteen with brackets.", "(−4)² = 16")','("With brackets, minus four squared is plus sixteen.", "(−4)² = 16")'),
('("Make the bottoms the same. Both become sixths.", "3/6 + 2/6")','("Make the bottoms the same. Three sixths plus two sixths.", "3/6 + 2/6")'),
('("Three sixths plus two sixths is five sixths.", "= 5/6")','("That is five sixths.", "= 5/6")'),
('("One oh three is three more than a hundred. One oh four is four more.", "+3 and +4")','("How far over a hundred? Plus three, and plus four.", "+3 and +4")'),
('("Ninety seven is three less than a hundred. Ninety six is four less.", "−3 and −4")','("How far from a hundred? Minus three, and minus four.", "−3 and −4")'),
('("Taking away a negative is the same as adding.", "− (−3) = + 3")','("Minus minus three is plus three.", "− (−3) = + 3")'),
('("Then stick twenty five on the end.", "5² = 25")','("Then five squared is twenty five. Stick it on the end.", "5² = 25")'),
('("Then put twenty five on the end.", "5² = 25")','("Then five squared is twenty five. Put it on the end.", "5² = 25")'),
('("Write it out twice.", "(x + 3)(x + 3)")','("Write it twice. x plus three, times x plus three.", "(x + 3)(x + 3)")'),
('("Multiply every part. x squared, three x, three x, nine.", "x² + 3x + 3x + 9")','("Multiply every part. x squared, plus three x, plus three x, plus nine.", "x² + 3x + 3x + 9")'),
('("Collect the x terms.", "= x² + 6x + 9")','("That is x squared, plus six x, plus nine.", "= x² + 6x + 9")'),
('("A power of minus one means one over the number.", "x⁻¹ = 1/x")','("A power of minus one means one over the number.", "1 ÷ 5")'),
('("Multiply both numbers by ten. The answer doesn\'t change.", "0.6 ÷ 0.2 = 6 ÷ 2")','("Times both by ten. It becomes six divided by two.", "= 6 ÷ 2")'),
('("A negative times a negative is positive.", "− × − = +")','("Minus times minus is plus.", "− × − = +")'),
('("When they\'re equal, go left to right.", "÷ and × → left to right")','("When they\'re equal, go left to right.", "left to right")'),
('("Put minus three in brackets.", "x² = (−3)²")','("x squared is minus three, in brackets, squared.", "x² = (−3)²")'),
('("Give them the same number of decimal places.", "0.5 = 0.50")','("Zero point five is the same as zero point five zero.", "0.5 = 0.50")'),
('("Fifty hundredths beats forty five hundredths.", "0.50 > 0.45")','("Zero point five zero beats zero point four five.", "0.50 > 0.45")'),
('("Up ten percent. A hundred becomes a hundred and ten.", "100 + 10% = 110")','("A hundred plus ten percent is a hundred and ten.", "100 + 10% = 110")'),
('("Ten percent of a hundred and ten is eleven. Take it away.", "110 − 11 = 99")','("Now ten percent is eleven. A hundred and ten minus eleven is ninety nine.", "110 − 11 = 99")'),
('("A square metre is a hundred by a hundred.", "100 × 100 = 10 000")','("So it is one hundred times one hundred. That is ten thousand.", "100 × 100 = 10000")'),
]
for a,b in R:
    assert a in s,a; s=s.replace(a,b)
open("data.py","w").write(s)
y=open("sync.py").read()
y=y.replace('"x":["x"]}','"x":["x"],"m":["metre"],"cm":["centimetres"],"and":["and"]}')
open("sync.py","w").write(y)
c=open("cori.py").read().replace("/home/claude/gcsevisualmaths-media/tts/job.json","/home/claude/trap/j/job.json"); open("cori.py","w").write(c)
