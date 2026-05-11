import React, { useState, useRef, useEffect } from 'react';
import { Check, X, Move, Search } from 'lucide-react';

interface CropToolProps {
  imageUrl: string;
  onCrop: (crop: { x: number, y: number, width: number, height: number }) => void;
  onCancel: () => void;
}

const CropTool: React.FC<CropToolProps> = ({ imageUrl, onCrop, onCancel }) => {
  const [crop, setCrop] = useState({ x: 10, y: 10, width: 80, height: 80 }); // Percentages
  const imgRef = useRef<HTMLImageElement>(null);
  const isDragging = useRef(false);
  const startPos = useRef({ x: 0, y: 0 });

  const handleMouseDown = (e: React.MouseEvent) => {
    isDragging.current = true;
    startPos.current = { x: e.clientX, y: e.clientY };
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging.current || !imgRef.current) return;
    
    const dx = ((e.clientX - startPos.current.x) / imgRef.current.clientWidth) * 100;
    const dy = ((e.clientY - startPos.current.y) / imgRef.current.clientHeight) * 100;
    
    setCrop(prev => ({
      ...prev,
      x: Math.max(0, Math.min(100 - prev.width, prev.x + dx)),
      y: Math.max(0, Math.min(100 - prev.height, prev.y + dy))
    }));
    
    startPos.current = { x: e.clientX, y: e.clientY };
  };

  const handleMouseUp = () => {
    isDragging.current = false;
  };

  const finalizeCrop = () => {
    if (!imgRef.current) return;
    const { naturalWidth, naturalHeight } = imgRef.current;
    
    onCrop({
      x: Math.round((crop.x / 100) * naturalWidth),
      y: Math.round((crop.y / 100) * naturalHeight),
      width: Math.round((crop.width / 100) * naturalWidth),
      height: Math.round((crop.height / 100) * naturalHeight)
    });
  };

  return (
    <div className="absolute inset-0 z-50 bg-black/80 backdrop-blur-sm flex flex-col items-center justify-center p-8">
      <div className="bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-w-4xl max-h-full">
        <div className="p-4 border-b border-slate-700 flex justify-between items-center bg-slate-800">
          <div className="flex items-center gap-2">
            <div className="p-2 bg-blue-500 rounded-lg"><Move className="w-4 h-4 text-white" /></div>
            <h3 className="font-bold text-sm">Interactive Crop Tool</h3>
          </div>
          <div className="flex items-center gap-2">
            <button onClick={onCancel} className="p-2 hover:bg-slate-700 rounded-lg text-slate-400"><X className="w-5 h-5" /></button>
          </div>
        </div>

        <div className="relative p-4 flex-1 overflow-hidden flex items-center justify-center bg-slate-950">
           <div className="relative group cursor-crosshair">
             <img 
               ref={imgRef}
               src={imageUrl} 
               alt="to crop" 
               className="max-w-full max-h-[60vh] select-none"
               onMouseDown={(e) => e.preventDefault()}
             />
             
             {/* Crop Overlay */}
             <div 
               className="absolute border-2 border-blue-500 bg-blue-500/10 shadow-[0_0_0_9999px_rgba(0,0,0,0.6)] cursor-move"
               style={{
                 left: `${crop.x}%`,
                 top: `${crop.y}%`,
                 width: `${crop.width}%`,
                 height: `${crop.height}%`
               }}
               onMouseDown={handleMouseDown}
               onMouseMove={handleMouseMove}
               onMouseUp={handleMouseUp}
               onMouseLeave={handleMouseUp}
             >
               {/* Handles (Simplified) */}
               <div className="absolute -right-1 -bottom-1 w-3 h-3 bg-blue-500 rounded-full cursor-nwse-resize" />
             </div>
           </div>
        </div>

        <div className="p-4 border-t border-slate-700 bg-slate-900 flex justify-between items-center">
           <div className="text-[10px] text-slate-500 uppercase font-bold">
             Drag box to position • Use handles to resize
           </div>
           <div className="flex items-center gap-3">
             <button 
                onClick={onCancel}
                className="px-4 py-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
             >
               Cancel
             </button>
             <button 
                onClick={finalizeCrop}
                className="flex items-center gap-2 px-6 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-xl font-bold text-sm transition-all shadow-lg shadow-blue-500/20"
             >
               <Check className="w-4 h-4" /> Save Crop
             </button>
           </div>
        </div>
      </div>
    </div>
  );
};

export default CropTool;
