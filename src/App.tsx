import React, { useState, useEffect, useCallback } from 'react';
import { api } from './api';
import CropTool from './components/CropTool';
import { 
  ChevronLeft, ChevronRight, Trash2, Scissors, 
  Move, Info, AlertTriangle, CheckCircle, 
  Keyboard, Search, BarChart2, RefreshCw,
  Shuffle, ZoomIn, Maximize, RotateCcw
} from 'lucide-react';

interface ClassInfo {
  name: string;
  count: number;
  description: any;
}

interface ImageData {
  filename: string;
  class_name: string;
  url: string;
  size: number;
  resolution: string;
}

const App: React.FC = () => {
  const [classes, setClasses] = useState<ClassInfo[]>([]);
  const [selectedClass, setSelectedClass] = useState<string>('');
  const [images, setImages] = useState<ImageData[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState<any>(null);
  const [showCrop, setShowCrop] = useState(false);
  const moveRef = useRef<HTMLDivElement>(null);

  const currentImage = images[currentIndex];

  const fetchClasses = async () => {
    const res = await api.getClasses();
    setClasses(res.data);
    if (!selectedClass && res.data.length > 0) {
      setSelectedClass(res.data[0].name);
    }
  };

  const fetchImages = async (className: string) => {
    setLoading(true);
    try {
      const res = await api.getImages(className);
      setImages(res.data.images);
      setCurrentIndex(0);
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  const refreshStats = async () => {
    const res = await api.getStats();
    setStats(res.data);
  };

  useEffect(() => {
    fetchClasses();
    refreshStats();
  }, []);

  useEffect(() => {
    if (selectedClass) {
      fetchImages(selectedClass);
    }
  }, [selectedClass]);

  const handleNext = useCallback(() => {
    setCurrentIndex((prev) => (prev + 1) % images.length);
  }, [images.length]);

  const handlePrev = useCallback(() => {
    setCurrentIndex((prev) => (prev - 1 + images.length) % images.length);
  }, [images.length]);

  const handleDelete = async () => {
    if (!currentImage) return;
    if (confirm(`Delete ${currentImage.filename}?`)) {
      await api.deleteImage(currentImage.class_name, currentImage.filename);
      const newImages = images.filter((_, i) => i !== currentIndex);
      setImages(newImages);
      if (currentIndex >= newImages.length) {
        setCurrentIndex(Math.max(0, newImages.length - 1));
      }
      refreshStats();
    }
  };

  const handleMove = async (destClass: string) => {
    if (!currentImage) return;
    await api.moveImage(currentImage.filename, currentImage.class_name, destClass);
    const newImages = images.filter((_, i) => i !== currentIndex);
    setImages(newImages);
    if (currentIndex >= newImages.length) {
        setCurrentIndex(Math.max(0, newImages.length - 1));
    }
    refreshStats();
  };

  const handleCrop = async (crop: { x: number, y: number, width: number, height: number }) => {
    if (!currentImage) return;
    await api.cropImage(currentImage.filename, currentImage.class_name, crop);
    setShowCrop(false);
    // Reload image by adding a timestamp to URL? Or just re-fetch.
    fetchImages(selectedClass);
  };

  // Keyboard Shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement) return;
      
      switch (e.key.toLowerCase()) {
        case 'd':
        case 'arrowright':
          handleNext();
          break;
        case 'a':
        case 'arrowleft':
          handlePrev();
          break;
        case 'delete':
        case 'x':
          handleDelete();
          break;
        case 'c':
          setShowCrop(!showCrop);
          break;
        case 'm':
          moveRef.current?.scrollIntoView({ behavior: 'smooth' });
          break;
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleNext, handlePrev, currentImage, showCrop]);

  return (
    <div className="h-screen w-screen bg-slate-950 text-slate-100 flex overflow-hidden font-sans">
      {/* LEFT PANEL */}
      {showCrop && currentImage && (
        <CropTool 
          imageUrl={`http://localhost:8000${currentImage.url}`}
          onCrop={handleCrop}
          onCancel={() => setShowCrop(false)}
        />
      )}
      <div className="w-80 border-r border-slate-800 flex flex-col bg-slate-900/50">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between">
          <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-indigo-500 bg-clip-text text-transparent">
            FashionCuration
          </h1>
          <BarChart2 className="w-5 h-5 text-slate-400" />
        </div>
        
        <div className="flex-1 overflow-y-auto p-4 space-y-6">
          {/* Class Selector */}
          <section>
            <label className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 block">
              Dataset Classes
            </label>
            <select 
              value={selectedClass} 
              onChange={(e) => setSelectedClass(e.target.value)}
              className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
            >
              {classes.map(c => (
                <option key={c.name} value={c.name}>{c.name} ({c.count})</option>
              ))}
            </select>
          </section>

          {/* Current Class Info */}
          {selectedClass && (
            <section className="bg-slate-800/50 rounded-xl p-4 border border-slate-700/50">
              <div className="flex items-center gap-2 mb-2">
                <Info className="w-4 h-4 text-blue-400" />
                <h3 className="font-semibold text-sm">{selectedClass}</h3>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed">
                {classes.find(c => c.name === selectedClass)?.description.definition}
              </p>
              
              <div className="mt-4">
                <h4 className="text-[10px] font-bold text-slate-500 uppercase mb-2">Distinguishing Features</h4>
                <ul className="text-xs space-y-1">
                  {classes.find(c => c.name === selectedClass)?.description.features?.map((f: string) => (
                    <li key={f} className="flex items-center gap-2">
                      <div className="w-1 h-1 bg-blue-500 rounded-full" />
                      {f}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="mt-4 p-2 bg-amber-500/10 border border-amber-500/20 rounded-lg">
                <div className="flex items-center gap-2 text-amber-400 mb-1">
                  <AlertTriangle className="w-3 h-3" />
                  <span className="text-[10px] font-bold uppercase">Common Mistakes</span>
                </div>
                <p className="text-[10px] text-amber-200/70">
                   {classes.find(c => c.name === selectedClass)?.description.mistakes}
                </p>
              </div>
            </section>
          )}

          {/* Keyboard Shortcuts Help */}
          <section>
             <h4 className="text-xs font-semibold text-slate-500 mb-2 flex items-center gap-2">
               <Keyboard className="w-3 h-3" /> Shortcuts
             </h4>
             <div className="grid grid-cols-2 gap-2">
               {[
                 { key: 'A / ←', action: 'Prev' },
                 { key: 'D / →', action: 'Next' },
                 { key: 'X / Del', action: 'Delete' },
                 { key: 'C', action: 'Crop' },
                 { key: 'M', action: 'Move' },
                 { key: 'Z', action: 'Zoom' },
               ].map(s => (
                 <div key={s.action} className="bg-slate-800 p-1.5 rounded flex justify-between items-center text-[10px]">
                   <span className="text-slate-400">{s.action}</span>
                   <kbd className="bg-slate-700 px-1 rounded text-slate-200">{s.key}</kbd>
                 </div>
               ))}
             </div>
          </section>
        </div>
      </div>

      {/* CENTER PANEL */}
      <div className="flex-1 flex flex-col bg-black relative">
        {/* Top Header */}
        <div className="h-14 border-b border-slate-800 flex items-center justify-between px-6 bg-slate-900/80 backdrop-blur-md z-10">
          <div className="flex items-center gap-4">
            <span className="text-sm font-medium text-slate-400">
              Image <span className="text-slate-100">{currentIndex + 1}</span> of <span className="text-slate-100">{images.length}</span>
            </span>
            <div className="h-4 w-[1px] bg-slate-800" />
            <span className="text-xs text-slate-500">{currentImage?.filename}</span>
          </div>
          
          <div className="flex items-center gap-2">
            <button className="p-2 hover:bg-slate-800 rounded-lg transition-colors" title="Fullscreen"><Maximize className="w-4 h-4" /></button>
            <button className="p-2 hover:bg-slate-800 rounded-lg transition-colors" title="Zoom In"><ZoomIn className="w-4 h-4" /></button>
            <button className="p-2 hover:bg-slate-800 rounded-lg transition-colors" title="Reset"><RotateCcw className="w-4 h-4" /></button>
          </div>
        </div>

        {/* Image Display */}
        <div className="flex-1 flex items-center justify-center p-8 overflow-hidden relative group">
          {loading ? (
            <RefreshCw className="w-8 h-8 text-blue-500 animate-spin" />
          ) : currentImage ? (
            <div className="relative max-w-full max-h-full flex items-center justify-center">
               <img 
                src={`http://localhost:8000${currentImage.url}`} 
                alt="preview"
                className="max-w-full max-h-full object-contain shadow-2xl rounded-sm transition-transform duration-300"
              />
              
              {/* Navigation Overlays */}
              <button 
                onClick={handlePrev}
                className="absolute left-0 top-1/2 -translate-y-1/2 -translate-x-4 opacity-0 group-hover:opacity-100 group-hover:-translate-x-12 transition-all p-3 bg-white/10 backdrop-blur-md rounded-full hover:bg-white/20"
              >
                <ChevronLeft className="w-8 h-8" />
              </button>
              <button 
                onClick={handleNext}
                className="absolute right-0 top-1/2 -translate-y-1/2 translate-x-4 opacity-0 group-hover:opacity-100 group-hover:translate-x-12 transition-all p-3 bg-white/10 backdrop-blur-md rounded-full hover:bg-white/20"
              >
                <ChevronRight className="w-8 h-8" />
              </button>
            </div>
          ) : (
            <div className="text-slate-500 flex flex-col items-center gap-4">
              <Search className="w-12 h-12 opacity-20" />
              <p>No images found in this class.</p>
            </div>
          )}
        </div>

        {/* Footer controls */}
        <div className="h-20 border-t border-slate-800 bg-slate-900/80 backdrop-blur-md flex items-center justify-center gap-4 px-6">
           <button onClick={handlePrev} className="flex flex-col items-center gap-1 group">
             <div className="p-3 bg-slate-800 rounded-xl group-hover:bg-slate-700 transition-colors"><ChevronLeft className="w-5 h-5" /></div>
             <span className="text-[10px] text-slate-500 font-bold uppercase">Prev (A)</span>
           </button>

           <div className="w-[1px] h-10 bg-slate-800" />

           <button onClick={handleDelete} className="flex flex-col items-center gap-1 group">
             <div className="p-3 bg-red-500/10 text-red-500 rounded-xl group-hover:bg-red-500 group-hover:text-white transition-all"><Trash2 className="w-5 h-5" /></div>
             <span className="text-[10px] text-slate-500 font-bold uppercase">Delete (X)</span>
           </button>

           <button onClick={() => setShowCrop(!showCrop)} className="flex flex-col items-center gap-1 group">
             <div className={`p-3 rounded-xl transition-all ${showCrop ? 'bg-blue-500 text-white' : 'bg-slate-800 text-slate-100 group-hover:bg-slate-700'}`}><Scissors className="w-5 h-5" /></div>
             <span className="text-[10px] text-slate-500 font-bold uppercase">Crop (C)</span>
           </button>

           <button onClick={() => moveRef.current?.scrollIntoView({ behavior: 'smooth' })} className="flex flex-col items-center gap-1 group">
             <div className="p-3 bg-slate-800 rounded-xl group-hover:bg-slate-700 transition-colors"><Move className="w-5 h-5" /></div>
             <span className="text-[10px] text-slate-500 font-bold uppercase">Move (M)</span>
           </button>

           <div className="w-[1px] h-10 bg-slate-800" />

           <button onClick={handleNext} className="flex flex-col items-center gap-1 group">
             <div className="p-3 bg-slate-800 rounded-xl group-hover:bg-slate-700 transition-colors"><ChevronRight className="w-5 h-5" /></div>
             <span className="text-[10px] text-slate-500 font-bold uppercase">Next (D)</span>
           </button>
        </div>
      </div>

      {/* RIGHT PANEL */}
      <div className="w-72 border-l border-slate-800 bg-slate-900/50 flex flex-col">
        <div className="p-4 border-b border-slate-800">
          <h2 className="text-sm font-bold flex items-center gap-2">
            <BarChart2 className="w-4 h-4 text-blue-400" /> Image Metadata
          </h2>
        </div>

        <div className="p-4 space-y-4 overflow-y-auto flex-1">
          {currentImage ? (
            <>
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-1">
                  <label className="text-[10px] font-bold text-slate-500 uppercase">Resolution</label>
                  <p className="text-sm font-medium">{currentImage.resolution}</p>
                </div>
                <div className="space-y-1">
                  <label className="text-[10px] font-bold text-slate-500 uppercase">File Size</label>
                  <p className="text-sm font-medium">{(currentImage.size / 1024).toFixed(1)} KB</p>
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-[10px] font-bold text-slate-500 uppercase">Review Status</label>
                <div className="flex items-center gap-2 text-green-400 bg-green-500/10 p-2 rounded-lg border border-green-500/20">
                  <CheckCircle className="w-4 h-4" />
                  <span className="text-xs font-medium">Valid Data Point</span>
                </div>
              </div>

              <div ref={moveRef} className="pt-4 border-t border-slate-800">
                <h3 className="text-xs font-bold text-slate-400 mb-3 uppercase tracking-tighter">Move to Another Class</h3>
                <div className="space-y-1 max-h-60 overflow-y-auto pr-2 custom-scrollbar">
                  {classes.filter(c => c.name !== selectedClass).map(c => (
                    <button 
                      key={c.name}
                      onClick={() => handleMove(c.name)}
                      className="w-full text-left p-2 rounded-md hover:bg-slate-800 text-xs text-slate-300 transition-colors flex justify-between items-center group"
                    >
                      <span>{c.name}</span>
                      <ChevronRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                    </button>
                  ))}
                </div>
              </div>
            </>
          ) : (
            <div className="text-slate-600 text-center py-12 italic text-xs">
              Select an image to see details
            </div>
          )}
        </div>

        {/* Global Progress */}
        <div className="p-4 border-t border-slate-800 bg-slate-900">
          <div className="flex justify-between text-[10px] font-bold text-slate-500 uppercase mb-2">
            <span>Overall Progress</span>
            <span>{stats ? ((stats.total_images / 200000) * 100).toFixed(1) : 0}%</span>
          </div>
          <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
            <div 
              className="h-full bg-blue-500 transition-all duration-500" 
              style={{ width: stats ? `${(stats.total_images / 200000) * 100}%` : '0%' }} 
            />
          </div>
          <div className="mt-3 flex justify-between items-center text-[10px]">
             <span className="text-slate-400">Total: {stats?.total_images.toLocaleString()}</span>
             <span className="text-red-400">Rejected: {stats?.rejected_count}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;
