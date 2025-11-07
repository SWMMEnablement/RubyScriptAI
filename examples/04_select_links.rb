# Select links based on criteria
# This example selects all links with diameter greater than 300mm

net = WSApplication.current_network
net.clear_selection

selected_count = 0
net.row_objects('_links').each do |link|
  if link['diameter'] && link['diameter'] > 300
    link.selected = true
    selected_count += 1
    puts "Selected link: #{link.id}, Diameter: #{link['diameter']}mm"
  end
end

puts "\nTotal links selected: #{selected_count}"
