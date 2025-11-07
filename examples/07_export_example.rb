# Export network data to CSV using ODEC
# Open Data Export Centre (ODEC) example

net = WSApplication.current_network

begin
  # Export nodes and conduits to CSV files
  net.odec_export_ex(
    'CSV',                              # File type
    'export_config.cfg',                # Config file path
    {'Use Display Names' => true},     # Options
    'hw_node', 'exported_nodes.csv',   # Table and output file
    'hw_conduit', 'exported_conduits.csv'
  )
  
  puts "Export successful!"
  puts "Files created:"
  puts "  - exported_nodes.csv"
  puts "  - exported_conduits.csv"
rescue => e
  puts "Export error: #{e.message}"
  puts "Note: This requires a proper config file and InfoWorks ICM environment"
end
