# Modify field values for network objects
# This example adjusts ground levels for all nodes

net = WSApplication.current_network

count = 0
original_values = []

net.row_objects('_nodes').each do |node|
  if node['ground_level']
    original = node['ground_level']
    original_values << original
    
    # Adjust ground level by 10 units
    node['ground_level'] = original + 10.0
    node.write
    count += 1
    
    puts "Node #{node.id}: #{original} -> #{node['ground_level']}"
  end
end

net.commit('Adjusted ground levels by +10.0 units')
puts "\nUpdated #{count} node elevations"
puts "Changes committed to network"
