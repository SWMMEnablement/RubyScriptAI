# Working with Arrays and Loops
# Ruby fundamentals for ICM scripting

# Array of pipe types
pipe_types = ['Conduit', 'Pump', 'Orifice', 'Weir', 'Outlet']

puts "Pipe Types in ICM:"
pipe_types.each_with_index do |type, index|
  puts "  #{index + 1}. #{type}"
end

# While loop example
puts "\nCounting example:"
i = 1
while i <= 5
  puts "  Count: #{i}"
  i += 1
end

# Working with numbers
puts "\nCalculation examples:"
diameter = 300.0
radius = diameter / 2.0
area = Math::PI * radius ** 2

puts "  Diameter: #{diameter}mm"
puts "  Radius: #{radius}mm"
puts "  Area: #{area.round(2)}mm²"
