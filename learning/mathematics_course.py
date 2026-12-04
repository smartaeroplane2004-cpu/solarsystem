COURSE = {
    'name': 'Mathematics',
    'intro': 'Start with numbers and everyday calculations, then build towards algebra, geometry, trigonometry and advanced problem-solving.',
    'levels': [
        ('foundations', 'Foundations', [
            ('Number sense and order of operations', [
                'Place value tells you what a digit contributes. In 3,407, the 4 represents 400. On a number line, numbers increase to the right, so −2 is greater than −5. To add a negative number, move left. For example, 3 + (−5) = −2.',
                'Evaluate brackets first, then powers, then multiplication and division from left to right, then addition and subtraction from left to right. In 18 ÷ 3 × 2 + 4², first calculate 4² = 16, then 18 ÷ 3 × 2 = 6 × 2 = 12. The result is 28.',
            ], 'Calculate 20 − 12 ÷ 3 × 2 + (−3)².',
             '21. Division and multiplication give 8, the power gives 9, and 20 − 8 + 9 = 21.'),
            ('Fractions, decimals and percentages', [
                'A fraction represents division. To add fractions, write them with a common denominator. For example, 1/4 + 1/6 = 3/12 + 2/12 = 5/12. To multiply fractions, multiply the numerators and denominators, then simplify. To divide by a nonzero fraction, multiply by its reciprocal.',
                'Percent means per hundred. To convert 0.35 to a percentage, multiply by 100 to get 35%. A 15% discount on $80 removes 0.15 × $80 = $12, leaving $68. You can also multiply $80 by 0.85 because you pay 85% of the original price.',
            ], 'Find 2/3 + 1/4 and the price of a $60 item after a 20% discount.',
             '11/12, since 8/12 + 3/12 = 11/12. The discounted price is $48 because 60 × 0.80 = 48.'),
            ('Ratios, rates and proportional reasoning', [
                'A ratio compares quantities in order. A 2 to 3 ratio of juice to water has 5 total parts. In 750 mL of drink, each part is 150 mL, so there are 300 mL of juice and 450 mL of water.',
                'A rate compares quantities in different units. A cyclist travelling 36 km in 2 hours averages 36 ÷ 2 = 18 km/h. A proportional relationship keeps the same multiplier. If each notebook costs $3, the total is 3 times the number bought. A fixed delivery fee would break that direct proportionality.',
            ], 'A recipe for 4 people uses 300 g of rice. How much does it use for 6 people?',
             '450 g. Divide 300 by 4 to get 75 g per person, then multiply by 6.'),
            ('Basic geometry and measurement', [
                'Perimeter measures distance around a shape. Area measures its surface. A 7 cm by 4 cm rectangle has perimeter 2(7 + 4) = 22 cm and area 7 × 4 = 28 cm². A triangle has area ½ × base × perpendicular height. A circle has circumference 2πr and area πr², where r is the radius.',
                'Angles on a straight line add to 180°, and angles around a point add to 360°. The interior angles of a flat triangle add to 180°. Volume measures three-dimensional space. A rectangular prism with sides 4 cm, 3 cm and 2 cm has volume 24 cm³.',
            ], 'Find the third angle of a triangle with angles 45° and 65°, and its area if its base is 8 cm and perpendicular height is 5 cm.',
             '70°, from 180 − 45 − 65. The area is 20 cm², from ½ × 8 × 5.'),
            ('Addition and subtraction', [
                'Addition combines quantities. Start at 4 and count forward three steps to find 4 + 3 = 7. Make ten to add larger numbers: 8 + 6 becomes 8 + 2 + 4 = 14.',
                'Subtraction can mean taking away or finding a difference. For 12 − 9, count from 9 up to 12. Check with the inverse operation: 9 + 3 = 12.',
            ], 'A team has 13 flags and gives away 5. How many flags are left?',
             '8 flags. Check by adding 8 + 5 to get 13.'),
            ('Multiplication and division', [
                'Multiplication finds the total in equal groups. Three groups of four give 4 + 4 + 4 = 12. Draw three rows of four counters to see the array.',
                'Division can share a total into equal groups or count how many groups fit. In 12 ÷ 3 = 4, sharing 12 counters into three groups gives four per group. Check using 3 × 4 = 12.',
            ], 'Share 20 counters between five players. How many does each receive?',
             '4 counters each because 5 × 4 = 20.'),
        ]),
        ('developing', 'Developing', [
            ('Algebraic expressions and equations', [
                'A variable represents a number. In 3x + 5, the coefficient of x is 3, and 5 is a constant. Combine like terms with the same variables and powers. For example, 3x + 2x − 4 = 5x − 4, while x² and x are unlike terms.',
                'An equation states that two expressions are equal. Keep it balanced by applying the same operation to both sides. To solve 3x − 4 = 11, add 4 to both sides to get 3x = 15, then divide by 3. Check x = 5 by substituting to get 15 − 4 = 11.',
            ], 'Solve 4x + 7 = 2x − 3 and check your result.',
             'Subtract 2x and 7 from both sides to get 2x = −10, so x = −5. Both original sides evaluate to −13.'),
            ('Algebraic expansions and factorisation', [
                'Use the distributive law to multiply every term inside a bracket: a(b + c) = ab + ac. For example, −3(2x − 4) = −6x + 12. When multiplying two brackets, distribute each term in the first across the second.',
                'Expand (2x − 3)(x + 4) as 2x² + 8x − 3x − 12, then combine like terms to get 2x² + 5x − 12. Squaring a bracket means multiplying it by itself: (x + 5)² = x² + 10x + 25.',
                'Factorisation reverses expansion. In 6x² − 9x, both terms contain 3x, so the factored form is 3x(2x − 3). In x² + 7x + 12, find two numbers that add to 7 and multiply to 12. The pair 3 and 4 gives (x + 3)(x + 4). Expand to check.',
            ], 'Expand (x − 4)(x + 2), then factor x² − 9.',
             'The expansion is x² + 2x − 4x − 8 = x² − 2x − 8. The factorisation is (x − 3)(x + 3) because the middle terms cancel.'),
            ('Linear graphs and simultaneous equations', [
                'In y = mx + b, m is the gradient (change in y divided by change in x) and b is the y-intercept. For y = 2x + 1, plot (0, 1) and (2, 5), then draw the line through them. Its gradient is (5 − 1)/(2 − 0) = 2.',
                'Solving simultaneous equations finds values that make both equations true. The lines y = 2x + 1 and y = −x + 7 intersect where 2x + 1 = −x + 7. Solve 3x = 6 to get x = 2, then substitute to get y = 5.',
            ], 'Find where y = 3x − 1 meets y = x + 5.',
             'Set 3x − 1 = x + 5, so 2x = 6 and x = 3. Substitution gives y = 8. The intersection is (3, 8).'),
            ('Similarity and the Pythagorean theorem', [
                'Similar shapes have equal corresponding angles and matching side lengths in the same ratio. A scale factor of 3 triples each length, multiplies each area by 3² = 9 and multiplies each volume by 3³ = 27.',
                'For a right triangle, a² + b² = c², where c is the hypotenuse, the side opposite the right angle. With legs of 6 cm and 8 cm, c = √(36 + 64) = 10 cm. If you know the hypotenuse and one leg, subtract their squares before taking the square root to find the other leg.',
            ], 'Find the missing leg when the hypotenuse is 13 cm and one leg is 5 cm.',
             '12 cm. Its square is 13² − 5² = 144, and the positive square root is 12.'),
            ('Right-triangle trigonometry', [
                'Choose an acute reference angle θ. The opposite side faces it, and the adjacent side touches it and is one of the legs. The hypotenuse stays opposite the right angle. Use SOH CAH TOA: sin θ = opposite/hypotenuse, cos θ = adjacent/hypotenuse, and tan θ = opposite/adjacent.',
                'If a 5 m ladder makes a 60° angle with level ground, its vertical reach is the opposite side. Use sin 60° = height/5, so height = 5 sin 60° ≈ 4.33 m. To find an angle given two legs, use inverse tangent: if opposite = 3 and adjacent = 4, θ = arctan(3/4) ≈ 36.9°. Set your calculator to degree mode for these examples.',
            ], 'A ramp rises 1.2 m over a horizontal distance of 4 m. Find the angle to the ground to one decimal place.',
             'About 16.7°. The rise is opposite and the run is adjacent, so the angle is arctan(1.2/4).'),
        ]),
        ('advanced', 'Advanced', [
            ('Quadratic equations and parabolas', [
                'A quadratic has the form ax² + bx + c with a ≠ 0. To solve x² − 5x + 6 = 0, factor to get (x − 2)(x − 3) = 0. A product is zero if at least one factor is zero, so the roots are 2 and 3. Those roots are where the graph of y = x² − 5x + 6 meets the x-axis.',
                'For any quadratic, use x = (−b ± √(b² − 4ac))/(2a). The discriminant b² − 4ac determines the number of real roots: two if positive, one repeated root if zero, and none if negative. Completing the square shows the vertex. For instance, y = x² − 4x + 1 = (x − 2)² − 3 has its minimum at (2, −3).',
            ], 'Find the roots of 2x² − 3x − 2 = 0.',
             'x = 2 or x = −1/2. The discriminant is 25, so the formula gives (3 ± 5)/4.'),
            ('Radians, the unit circle and trig graphs', [
                'A full turn is 2π radians, so 180° = π radians. Convert degrees to radians by multiplying by π/180. On the unit circle the point at angle θ measured anticlockwise from the positive x-axis has coordinates (cos θ, sin θ). Squaring and adding gives cos² θ + sin² θ = 1.',
                'Sine and cosine repeat every 2π radians. The graph of y = 3 sin(2x) has amplitude 3 and period π because 2x changes by 2π when x changes by π. Use the signs of the coordinates to find additional solutions. For example, sin θ = 1/2 at both π/6 and 5π/6 in one full turn.',
            ], 'Convert 225° to radians and determine the signs of its sine and cosine.',
             '225π/180 = 5π/4. Both sine and cosine are negative because the point is below and to the left of the origin.'),
            ('Probability and statistics', [
                'For equally likely outcomes, probability is favourable outcomes divided by total outcomes. Independent events do not affect one another. Two fair coin tosses both landing heads has probability ½ × ½ = ¼. Without replacement, probabilities can change: drawing two red balls from a bag of 3 red and 2 blue has probability (3/5) × (2/4) = 3/10.',
                'The mean is the total divided by the count. The median is the middle value after sorting, or the average of the two middle values for an even count. The range is largest minus smallest. For 2, 3, 3, 4, 18, the mean is 6, median is 3 and range is 16. Compare centre and spread together, especially when a large outlier pulls the mean.',
            ], 'Draw two cards without replacement from three labelled A, A and B. What is the probability that both are A?',
             '1/3. The first A has probability 2/3, then only one of the two remaining cards is A, giving (2/3) × (1/2).'),
            ('Functions, exponentials and logarithms', [
                'A function assigns one output to each input in its domain. For f(x) = 1/x, zero is outside the domain because division by zero is undefined. The range is the set of outputs the function can produce, which here is all nonzero real numbers.',
                'An exponential function multiplies by a constant factor per step. For example, 200(1.05)ᵗ models a quantity that starts at 200 and grows by 5% per time step. A logarithm recovers the exponent: log₂(8) = 3 because 2³ = 8. In real numbers, the logarithm’s input must be positive, and its base must be positive and different from 1.',
            ], 'A quantity starts at 50 and triples each hour. When does it reach 450?',
             'After 2 hours. Set 50 × 3ᵗ = 450, divide by 50, and use t = log₃(9) = 2.'),
            ('An introduction to calculus', [
                'A derivative gives the instantaneous rate of change, which is the gradient of the tangent to a graph. For a positive integer n, the derivative of xⁿ is nxⁿ⁻¹. If position is s(t) = t³ metres with t in seconds, velocity is s′(t) = 3t² metres per second, so at t = 2 the velocity is 12 m/s.',
                'A definite integral accumulates signed area or total change over an interval. If an object travels at 4 m/s for 3 seconds in the positive direction, the area under its velocity graph is a rectangle of area 4 × 3 = 12, giving a displacement of 12 m. For a variable velocity, subtract the values of an antiderivative at the endpoints.',
            ], 'Find the derivative of f(x) = 4x³ − 2x + 7 and the tangent gradient at x = 1.',
             'f′(x) = 12x² − 2, since the derivative of a constant is zero. At x = 1 the gradient is 10.'),
        ]),
    ],
}
