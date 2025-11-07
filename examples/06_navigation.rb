# Navigate network topology
# Shows how to traverse upstream and downstream connections

net = WSApplication.current_network

# Get a specific node (you'll need to use a valid node ID from your network)
# This is just an example structure

puts "Network Navigation Example"
puts "=" * 60

net.row_objects('_nodes').first(5).each do |node|
  puts "\nNode: #{node.id}"
  
  # Get upstream links
  if node.respond_to?(:us_links)
    us_links = node.us_links
    puts "  Upstream links: #{us_links.length}"
    us_links.each { |link| puts "    - #{link.id}" }
  end
  
  # Get downstream links
  if node.respond_to?(:ds_links)
    ds_links = node.ds_links
    puts "  Downstream links: #{ds_links.length}"
    ds_links.each { |link| puts "    - #{link.id}" }
  end
end
