# Display basic network information
# This script shows how to access the current network and its properties

net = WSApplication.current_network
puts "Welcome to #{WSApplication.version}"
puts "Network object: #{net}"
puts "Total nodes: #{net.row_objects('_nodes').length}"
puts "Total links: #{net.row_objects('_links').length}"
