import SwiftUI

struct ContentView: View {
    @EnvironmentObject var keyboardMonitor: KeyboardMonitor
    
    var body: some View {
        VStack(spacing: 20) {
            Text("Scheduling Assistant")
                .font(.largeTitle)
                .fontWeight(.bold)
            
            Text("Status: \(keyboardMonitor.isMonitoring ? "Monitoring" : "Not Monitoring")")
                .foregroundColor(keyboardMonitor.isMonitoring ? .green : .red)
                .font(.headline)
            
            if !keyboardMonitor.lastTypedText.isEmpty {
                Text("Last typed: \(keyboardMonitor.lastTypedText)")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            if keyboardMonitor.isMonitoring {
                Button("Stop Monitoring") {
                    keyboardMonitor.stopMonitoring()
                }
                .buttonStyle(.bordered)
            } else {
                Button("Start Monitoring") {
                    keyboardMonitor.startMonitoring()
                }
                .buttonStyle(.borderedProminent)
            }
        }
        .padding(40)
        .frame(width: 400, height: 300)
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
            .environmentObject(KeyboardMonitor())
    }
}