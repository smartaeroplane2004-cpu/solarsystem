"""Short financial literacy lessons with fictional examples."""
LEVELS = [
    ('beginner', 'Beginner', [
        ('Needs and wants', 'A need is something you rely on, such as lunch or transport. A want is something you would enjoy but can wait for. Context matters: a bus ticket can be a need when it is your way home.',
         'You have $8. Lunch costs $6 and a sticker costs $3. What can you pay for first, and how much is left?',
         'Pay $6 for lunch first. You have $2 left, so the sticker can wait.'),
        ('Make a money plan', 'A budget gives each dollar a job before you spend it. If you receive $15, you might plan $6 for spending, $7 for saving and $2 for giving. Those amounts add to $15.',
         'You receive $12 and set aside $5 to save and $2 to give. How much can you plan to spend?',
         '$5, because $12 − $5 − $2 = $5.'),
        ('Save for a goal', 'Choose a goal, find its cost and subtract what you already saved. Divide the remaining amount by what you can regularly save. Round up if the last period only needs part of the usual amount.',
         'A book costs $23. You have $8 and save $4 each week. How many weeks will it take?',
         'Four weeks. The gap is $15. Three weeks give $12, and four give $16.'),
    ]),
    ('developing', 'Developing', [
        ('Compare prices fairly', 'The unit price tells you the cost per equal amount. Divide price by quantity and make sure the units match. A bigger pack might cost less per item, but consider how many you will use.',
         'Four pencils cost $3. Six pencils cost $4.20. Which pack costs less per pencil?',
         'The six-pack is $0.70 per pencil. The four-pack is $0.75 per pencil.'),
        ('Spot repeat costs', 'A small cost can add up when it repeats. Multiply the cost by the number of payments to see the total. Check how often you actually use what you pay for.',
         'A game subscription costs $5 each month. How much does it cost over six months?',
         '$30, because six payments of $5 make $30.'),
        ('Give every purchase a purpose', 'Write down what you bought, what it cost and why you bought it. Group purchases by purpose, such as school, food or fun. This makes it easier to see where money went.',
         'You log $4 for lunch, $3 for notebooks and $2 for a snack. How much went to food?',
         '$6. Lunch and the snack share the Food purpose.'),
    ]),
    ('advanced', 'Advanced', [
        ('Understand compound interest', 'Simple interest is calculated on the original amount. Compound interest also applies to interest already added. In a fictional account earning 10% each year, $100 becomes $110 after one year.',
         'What is the balance after a second year if the account compounds annually at 10% and there are no fees or withdrawals?',
         '$121. The second year earns $11 because 10% applies to $110.'),
        ('Read the total cost of borrowing', 'Borrowing gives you money now and creates payments later. The total cost can include interest and fees. Multiply regular payments by their number and add any extra fees.',
         'A $60 item can be paid for with four $17 payments and a $3 fee. What is the total, and how much more is it than $60?',
         'The total is $71. That is $11 more than $60.'),
        ('Understand risk and diversification', 'Saving keeps money aside. Investing involves putting money into assets that can rise or fall in value. Diversification means spreading exposure across different assets, which can reduce the effect of a loss in one asset.',
         'In a pretend portfolio, one company loses half its value. Which portfolio is more exposed to that one loss: all $100 in that company, or $20 in it and $80 elsewhere?',
         'The first loses $50 from that company. The second loses $10 from it, assuming the other holdings stay the same.'),
    ]),
]

PURPOSES = ['Food', 'School', 'Transport', 'Fun', 'Gifts and giving', 'Other']
