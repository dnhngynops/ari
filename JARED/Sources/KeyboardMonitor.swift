import Foundation
import SwiftUI
import CoreGraphics
import AppKit

class KeyboardMonitor: ObservableObject {
    @Published var isMonitoring = false
    @Published var lastTypedText = ""
    @Published var showingDropdown = false
    @Published var searchText = ""
    @Published var clients: [String] = ["Producer Client 1", "Songwriter Client 2", "Artist Client 3"] // Sample clients
    
    private var eventTap: CFMachPort?
    private var runLoopSource: CFRunLoopSource?
    private var textBuffer = ""
    private let triggerPhrase = "how is the"
    private var overlayWindow: NSWindow?
    
    private let eventMask = (1 << CGEventType.keyDown.rawValue) | (1 << CGEventType.keyUp.rawValue)
    
    func startMonitoring() {
        guard !isMonitoring else { return }
        
        // Check for accessibility permissions
        let trusted = AXIsProcessTrusted()
        if !trusted {
            // Request accessibility permissions
            let options = [kAXTrustedCheckOptionPrompt.takeUnretainedValue() as String: true]
            AXIsProcessTrustedWithOptions(options as CFDictionary)
            return
        }
        
        // Create event tap
        eventTap = CGEvent.tapCreate(
            tap: .cgSessionEventTap,
            place: .headInsertEventTap,
            options: .defaultTap,
            eventsOfInterest: CGEventMask(eventMask),
            callback: { (proxy, type, event, refcon) -> Unmanaged<CGEvent>? in
                let monitor = Unmanaged<KeyboardMonitor>.fromOpaque(refcon!).takeUnretainedValue()
                return monitor.handleKeyboardEvent(proxy: proxy, type: type, event: event)
            },
            userInfo: Unmanaged.passUnretained(self).toOpaque()
        )
        
        guard let eventTap = eventTap else {
            print("Failed to create event tap")
            return
        }
        
        runLoopSource = CFMachPortCreateRunLoopSource(kCFAllocatorDefault, eventTap, 0)
        CFRunLoopAddSource(CFRunLoopGetCurrent(), runLoopSource, .commonModes)
        CGEvent.tapEnable(tap: eventTap, enable: true)
        
        isMonitoring = true
        print("Keyboard monitoring started")
    }
    
    func stopMonitoring() {
        guard isMonitoring else { return }
        
        if let eventTap = eventTap {
            CGEvent.tapEnable(tap: eventTap, enable: false)
            CFMachPortInvalidate(eventTap)
        }
        
        if let runLoopSource = runLoopSource {
            CFRunLoopRemoveSource(CFRunLoopGetCurrent(), runLoopSource, .commonModes)
        }
        
        eventTap = nil
        runLoopSource = nil
        isMonitoring = false
        textBuffer = ""
        hideDropdown()
        print("Keyboard monitoring stopped")
    }
    
    private func handleKeyboardEvent(proxy: CGEventTapProxy, type: CGEventType, event: CGEvent) -> Unmanaged<CGEvent>? {
        guard type == .keyDown else {
            return Unmanaged.passUnretained(event)
        }
        
        let keyCode = event.getIntegerValueField(.keyboardEventKeycode)
        
        // Handle Tab key when dropdown is showing
        if showingDropdown && keyCode == 48 { // Tab key
            showDropdownUI()
            return nil // Consume the tab event
        }
        
        // Handle Escape key to cancel dropdown
        if showingDropdown && keyCode == 53 { // Escape key
            hideDropdown()
            return nil // Consume the escape event
        }
        
        // Convert keycode to character
        if let character = characterForKeyCode(Int(keyCode)) {
            if character.isLetter || character.isWhitespace {
                textBuffer.append(character.lowercased())
                
                // Keep buffer to reasonable length
                if textBuffer.count > 100 {
                    textBuffer = String(textBuffer.suffix(50))
                }
                
                // Check for trigger phrase
                if textBuffer.hasSuffix(triggerPhrase) {
                    DispatchQueue.main.async {
                        self.triggerPhraseDetected()
                    }
                }
            }
        }
        
        return Unmanaged.passUnretained(event)
    }
    
    private func triggerPhraseDetected() {
        showingDropdown = true
        lastTypedText = "Detected: '\(triggerPhrase)'"
        print("Trigger phrase detected!")
        
        // Here we would show the overlay UI near the cursor
        // For now, we'll update the published properties
    }
    
    private func showDropdownUI() {
        // This is where we would show the actual dropdown/search interface
        // For now, let's simulate selecting the first client
        insertAvailability(for: clients.first ?? "Unknown Client")
    }
    
    private func insertAvailability(for client: String) {
        // This is where we would:
        // 1. Fetch calendar data for the client
        // 2. Format the availability text
        // 3. Replace the "how is the" text with the availability
        
        let availabilityText = "\(client) is available: Mon 2-4pm, Wed 10am-12pm, Fri 9am-11am"
        
        // For now, just type the replacement text
        // In a full implementation, we would replace the trigger phrase
        typeText(availabilityText)
        
        hideDropdown()
    }
    
    private func typeText(_ text: String) {
        // Simulate typing the availability text
        for char in text {
            let keyCode = keyCodeForCharacter(char)
            if let keyCode = keyCode {
                let keyDownEvent = CGEvent(keyboardEventSource: nil, virtualKey: keyCode, keyDown: true)
                let keyUpEvent = CGEvent(keyboardEventSource: nil, virtualKey: keyCode, keyDown: false)
                
                keyDownEvent?.post(tap: .cghidEventTap)
                keyUpEvent?.post(tap: .cghidEventTap)
            }
        }
    }
    
    private func characterForKeyCode(_ keyCode: Int) -> Character? {
        // Map keycodes to characters
        let keyCodeMap: [Int: Character] = [
            0: "a", 11: "b", 8: "c", 2: "d", 14: "e", 3: "f", 5: "g", 4: "h", 34: "i",
            38: "j", 40: "k", 37: "l", 46: "m", 45: "n", 31: "o", 35: "p", 12: "q",
            15: "r", 1: "s", 17: "t", 32: "u", 9: "v", 13: "w", 7: "x", 16: "y", 6: "z",
            49: " " // Space bar
        ]
        return keyCodeMap[keyCode]
    }
    
    private func keyCodeForCharacter(_ char: Character) -> CGKeyCode? {
        // This is a simplified mapping - in a full implementation you'd want a complete mapping
        let charMap: [Character: CGKeyCode] = [
            "a": 0, "b": 11, "c": 8, "d": 2, "e": 14, "f": 3, "g": 5, "h": 4, "i": 34,
            "j": 38, "k": 40, "l": 37, "m": 46, "n": 45, "o": 31, "p": 35, "q": 12,
            "r": 15, "s": 1, "t": 17, "u": 32, "v": 9, "w": 13, "x": 7, "y": 16, "z": 6,
            " ": 49, ":": 41, "-": 27
        ]
        return charMap[char.lowercased().first ?? " "]
    }
    
    private func hideDropdown() {
        showingDropdown = false
        searchText = ""
        overlayWindow?.close()
        overlayWindow = nil
    }
    
    deinit {
        stopMonitoring()
    }
}
