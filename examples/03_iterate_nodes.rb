# Iterate through all nodes and display their properties
# Demonstrates how to loop through network objects

net = WSApplication.current_network
nodes = net.row_objects('_nodes')

puts "Listing all #{nodes.length} nodes in the network:"
puts "-" * 60

nodes.each do |node|
  puts "Node ID: #{node.id}"
  puts "  X coordinate: #{node.x}"
  puts "  Y coordinate: #{node.y}"
  puts "  Ground level: #{node['ground_level']}" if node['ground_level']
  puts ""
end

puts "Complete!"
