import React, { useState, useEffect } from 'react';
import { Camera, Activity, Eye, Zap } from 'lucide-react';

interface ParkingSlot {
  id: string;
  occupied: boolean;
  confidence?: number;
  carColor?: string;
}

const ParkingLot: React.FC = () => {
  const [slots, setSlots] = useState<ParkingSlot[]>([
    // Row A
    { id: 'A1', occupied: false },
    { id: 'A2', occupied: true, confidence: 95, carColor: 'bg-red-500' },
    { id: 'A3', occupied: false },
    { id: 'A4', occupied: false },
    { id: 'A5', occupied: true, confidence: 87, carColor: 'bg-blue-500' },
    // Row B
    { id: 'B1', occupied: true, confidence: 92, carColor: 'bg-green-600' },
    { id: 'B2', occupied: false },
    { id: 'B3', occupied: false },
    { id: 'B4', occupied: true, confidence: 89, carColor: 'bg-gray-700' },
    { id: 'B5', occupied: false },
    // Row C
    { id: 'C1', occupied: false },
    { id: 'C2', occupied: true, confidence: 94, carColor: 'bg-yellow-500' },
    { id: 'C3', occupied: false },
    { id: 'C4', occupied: false },
    { id: 'C5', occupied: true, confidence: 91, carColor: 'bg-purple-600' },
  ]);

  const [scanning, setScanning] = useState(true);
  const [yoloActive, setYoloActive] = useState(true);
  const [manualMode, setManualMode] = useState(false);

  // Available car colors for random assignment
  const carColors = [
    'bg-red-500',
    'bg-blue-500',
    'bg-green-600',
    'bg-gray-700',
    'bg-yellow-500',
    'bg-purple-600',
    'bg-indigo-600',
    'bg-pink-500',
    'bg-orange-500',
    'bg-teal-600'
  ];

  const toggleSlotOccupancy = (slotId: string) => {
    if (!manualMode) return;
    
    setSlots(prevSlots => 
      prevSlots.map(slot => {
        if (slot.id === slotId) {
          if (slot.occupied) {
            // Remove car
            return {
              ...slot,
              occupied: false,
              confidence: undefined,
              carColor: undefined
            };
          } else {
            // Add car with random color and confidence
            const randomColor = carColors[Math.floor(Math.random() * carColors.length)];
            const randomConfidence = Math.floor(Math.random() * 20) + 80; // 80-99%
            
            return {
              ...slot,
              occupied: true,
              confidence: randomConfidence,
              carColor: randomColor
            };
          }
        }
        return slot;
      })
    );
  };

  const clearAllSlots = () => {
    if (!manualMode) return;
    
    setSlots(prevSlots => 
      prevSlots.map(slot => ({
        ...slot,
        occupied: false,
        confidence: undefined,
        carColor: undefined
      }))
    );
  };

  const fillAllSlots = () => {
    if (!manualMode) return;
    
    setSlots(prevSlots => 
      prevSlots.map(slot => {
        const randomColor = carColors[Math.floor(Math.random() * carColors.length)];
        const randomConfidence = Math.floor(Math.random() * 20) + 80;
        
        return {
          ...slot,
          occupied: true,
          confidence: randomConfidence,
          carColor: randomColor
        };
      })
    );
  };

  useEffect(() => {
    const interval = setInterval(() => {
      setScanning(prev => !prev);
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const occupiedCount = slots.filter(slot => slot.occupied).length;
  const vacantCount = slots.length - occupiedCount;

  return (
    <div className="min-h-screen bg-gray-900 p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div className="flex items-center space-x-4">
          <Camera className="w-8 h-8 text-blue-400" />
          <h1 className="text-3xl font-bold text-white">AI Parking Management System</h1>
        </div>
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-2">
            <div className={`w-3 h-3 rounded-full ${yoloActive ? 'bg-green-400 animate-pulse' : 'bg-gray-400'}`}></div>
            <span className="text-green-400 font-medium">YOLO Detection Active</span>
          </div>
          <div className="flex items-center space-x-2">
            <Eye className="w-4 h-4 text-orange-400" />
            <span className="text-orange-400 font-medium">OCR Reading Slot Numbers</span>
          </div>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setManualMode(!manualMode)}
              className={`px-4 py-2 rounded-lg font-medium transition-all duration-300 ${
                manualMode 
                  ? 'bg-blue-600 text-white shadow-lg' 
                  : 'bg-gray-600 text-gray-300 hover:bg-gray-500'
              }`}
            >
              {manualMode ? 'Manual Mode ON' : 'Enable Manual Mode'}
            </button>
          </div>
        </div>
      </div>

      <div className="flex space-x-8">
        {/* Parking Lot Visualization */}
        <div className="flex-1">
          <div className="bg-gray-800 rounded-lg p-8 relative overflow-hidden">
            {/* Grid Background */}
            <div className="absolute inset-0 opacity-20">
              <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
                <defs>
                  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
                    <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#4B5563" strokeWidth="1"/>
                  </pattern>
                </defs>
                <rect width="100%" height="100%" fill="url(#grid)" />
              </svg>
            </div>

            {/* Parking Lot Layout */}
            <div className="relative z-10">
              <h2 className="text-xl font-semibold text-white mb-6 text-center">Bird's Eye View - Parking Detection</h2>
              
              {/* Scanning Animation Overlay */}
              {scanning && (
                <div className="absolute inset-0 pointer-events-none">
                  <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-blue-400 to-transparent animate-pulse"></div>
                  <div className="absolute top-4 left-0 w-full h-1 bg-gradient-to-r from-transparent via-orange-400 to-transparent animate-pulse" style={{animationDelay: '0.5s'}}></div>
                </div>
              )}

              {/* Parking Slots Grid */}
              <div className="grid grid-cols-5 gap-6 max-w-4xl mx-auto">
                {slots.map((slot, index) => (
                  <div 
                    key={slot.id} 
                    className={`relative group ${manualMode ? 'cursor-pointer' : ''}`}
                    onClick={() => toggleSlotOccupancy(slot.id)}
                  >
                    {/* Slot Container */}
                    <div className={`
                      w-32 h-20 border-4 relative rounded-sm
                      ${slot.occupied 
                        ? 'bg-red-900/30 border-red-400' 
                        : 'bg-green-900/30 border-green-400'
                      }
                      ${manualMode 
                        ? 'hover:scale-105 hover:shadow-lg border-white hover:border-yellow-400' 
                        : 'border-white'
                      }
                      transition-all duration-300
                    `}>
                      {/* Slot Number */}
                      <div className="absolute inset-0 flex items-center justify-center">
                        <span className="text-white font-bold text-lg z-10">{slot.id}</span>
                      </div>

                      {/* Car if occupied */}
                      {slot.occupied && (
                        <div className={`
                          absolute inset-2 rounded-sm ${slot.carColor} 
                          shadow-lg transform rotate-0 opacity-90
                        `}>
                          {/* Car details */}
                          <div className="w-full h-full relative">
                            <div className="absolute top-1 left-2 w-2 h-2 bg-yellow-300 rounded-full opacity-80"></div>
                            <div className="absolute top-1 right-2 w-2 h-2 bg-yellow-300 rounded-full opacity-80"></div>
                            <div className="absolute bottom-1 left-3 w-1.5 h-1.5 bg-gray-800 rounded-full"></div>
                            <div className="absolute bottom-1 right-3 w-1.5 h-1.5 bg-gray-800 rounded-full"></div>
                          </div>
                        </div>
                      )}

                      {/* OCR Detection Box for Slot Number */}
                      <div className={`
                        absolute -inset-1 border-2 border-dashed border-orange-400 
                        rounded opacity-0 group-hover:opacity-100 transition-opacity duration-300
                      `}>
                        <div className="absolute -top-6 left-0 bg-orange-500 text-white text-xs px-2 py-1 rounded whitespace-nowrap">
                          OCR: {slot.id}
                        </div>
                      </div>

                      {/* YOLO Detection Box for Car */}
                      {slot.occupied && (
                        <div className={`
                          absolute -inset-2 border-2 border-dashed border-green-400 
                          rounded opacity-0 group-hover:opacity-100 transition-opacity duration-300
                        `}>
                          <div className="absolute -top-6 right-0 bg-green-500 text-white text-xs px-2 py-1 rounded whitespace-nowrap">
                            CAR DETECTED {slot.confidence}%
                          </div>
                        </div>
                      )}

                      {/* Status Badge */}
                      <div className={`
                        absolute -bottom-8 left-1/2 transform -translate-x-1/2
                        px-3 py-1 rounded-full text-xs font-semibold
                        ${slot.occupied 
                          ? 'bg-red-500 text-white' 
                          : 'bg-green-500 text-white'
                        }
                      `}>
                        {slot.occupied ? 'OCCUPIED' : 'VACANT'}
                      </div>

                      {/* Manual Mode Indicator */}
                      {manualMode && (
                        <div className="absolute -top-2 -right-2 w-4 h-4 bg-yellow-400 rounded-full animate-pulse">
                          <div className="absolute inset-0 flex items-center justify-center">
                            <div className="w-2 h-2 bg-yellow-600 rounded-full"></div>
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Connection Lines */}
                    {slot.occupied && (
                      <div className="absolute top-1/2 left-full w-8 border-t-2 border-dashed border-blue-400 opacity-50 group-hover:opacity-100 transition-opacity duration-300"></div>
                    )}
                  </div>
                ))}
              </div>

              {/* Row Labels */}
              <div className="absolute left-0 top-1/2 transform -translate-y-1/2 -translate-x-8">
                <div className="flex flex-col space-y-12 text-white font-bold text-lg">
                  <span>A</span>
                  <span>B</span>
                  <span>C</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Status Dashboard */}
        <div className="w-80">
          <div className="bg-gray-800 rounded-lg p-6 shadow-xl">
            <div className="flex items-center space-x-3 mb-6">
              <Activity className="w-6 h-6 text-blue-400" />
              <h3 className="text-xl font-semibold text-white">System Status</h3>
            </div>

            {/* Manual Controls */}
            {manualMode && (
              <div className="mb-6 p-4 bg-yellow-900/30 rounded-lg border border-yellow-600">
                <div className="flex items-center space-x-2 mb-3">
                  <div className="w-3 h-3 bg-yellow-400 rounded-full animate-pulse"></div>
                  <span className="text-yellow-400 font-medium">Manual Control Mode</span>
                </div>
                <div className="text-white text-sm mb-3">Click any parking slot to toggle occupancy</div>
                <div className="flex space-x-2">
                  <button
                    onClick={clearAllSlots}
                    className="flex-1 px-3 py-2 bg-red-600 hover:bg-red-700 text-white rounded text-sm font-medium transition-colors duration-200"
                  >
                    Clear All
                  </button>
                  <button
                    onClick={fillAllSlots}
                    className="flex-1 px-3 py-2 bg-green-600 hover:bg-green-700 text-white rounded text-sm font-medium transition-colors duration-200"
                  >
                    Fill All
                  </button>
                </div>
              </div>
            )}

            {/* Summary Stats */}
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="bg-gray-700 rounded-lg p-3 text-center">
                <div className="text-2xl font-bold text-white">{slots.length}</div>
                <div className="text-sm text-gray-300">Total Slots</div>
              </div>
              <div className="bg-red-900/50 rounded-lg p-3 text-center">
                <div className="text-2xl font-bold text-red-400">{occupiedCount}</div>
                <div className="text-sm text-gray-300">Occupied</div>
              </div>
              <div className="bg-green-900/50 rounded-lg p-3 text-center">
                <div className="text-2xl font-bold text-green-400">{vacantCount}</div>
                <div className="text-sm text-gray-300">Available</div>
              </div>
            </div>

            {/* Detection Method */}
            <div className="mb-6 p-4 bg-blue-900/30 rounded-lg">
              <div className="flex items-center space-x-2 mb-2">
                <Zap className="w-4 h-4 text-blue-400" />
                <span className="text-blue-400 font-medium">
                  {manualMode ? 'Manual Override' : 'Detection Method'}
                </span>
              </div>
              <div className="text-white text-sm">
                {manualMode ? 'Manual Control' : 'YOLO + OCR'}
              </div>
              <div className="text-gray-300 text-xs mt-1">
                {manualMode 
                  ? 'Click slots to manually control occupancy' 
                  : 'Real-time object detection and text recognition'
                }
              </div>
            </div>

            {/* Slot Status List */}
            <div className="space-y-2">
              <h4 className="text-white font-medium mb-3">Live Slot Status</h4>
              <div className="max-h-64 overflow-y-auto space-y-2">
                {slots.map(slot => (
                  <div 
                    key={slot.id}
                    className={`
                      flex items-center justify-between p-2 rounded
                      ${slot.occupied ? 'bg-red-900/30' : 'bg-green-900/30'}
                    `}
                  >
                    <span className="text-white font-mono">{slot.id}</span>
                    <div className="flex items-center space-x-2">
                      <span className={`
                        px-2 py-1 rounded text-xs font-medium
                        ${slot.occupied 
                          ? 'bg-red-500 text-white' 
                          : 'bg-green-500 text-white'
                        }
                      `}>
                        {slot.occupied ? 'OCCUPIED' : 'VACANT'}
                      </span>
                      {slot.occupied && slot.confidence && (
                        <span className="text-gray-300 text-xs">
                          {slot.confidence}%
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* System Indicators */}
            <div className="mt-6 pt-4 border-t border-gray-600 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-gray-300 text-sm">System Status</span>
                <span className={`text-sm font-medium ${manualMode ? 'text-yellow-400' : 'text-green-400'}`}>
                  {manualMode ? 'Manual' : 'Online'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-300 text-sm">Last Update</span>
                <span className="text-white text-sm">
                  {manualMode ? 'Manual' : 'Real-time'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-300 text-sm">Detection Accuracy</span>
                <span className="text-blue-400 text-sm font-medium">
                  {manualMode ? '100%' : '91.2%'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ParkingLot;