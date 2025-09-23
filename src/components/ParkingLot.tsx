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
                  <div key={slot.id} className="relative group">
                    {/* Slot Container */}
                    <div className={`
                      w-32 h-20 border-4 border-white relative rounded-sm
                      ${slot.occupied 
                        ? 'bg-red-900/30 border-red-400' 
                        : 'bg-green-900/30 border-green-400'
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
                <span className="text-blue-400 font-medium">Detection Method</span>
              </div>
              <div className="text-white text-sm">YOLO + OCR</div>
              <div className="text-gray-300 text-xs mt-1">Real-time object detection and text recognition</div>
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
                <span className="text-green-400 text-sm font-medium">Online</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-300 text-sm">Last Update</span>
                <span className="text-white text-sm">Real-time</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-300 text-sm">Detection Accuracy</span>
                <span className="text-blue-400 text-sm font-medium">91.2%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ParkingLot;