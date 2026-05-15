import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

export const api = {
  getClasses: () => axios.get(`${API_BASE}/classes`),
  getImages: (className: string, offset = 0, limit = 100) => 
    axios.get(`${API_BASE}/images/${className}`, { params: { offset, limit } }),
  deleteImage: (className: string, filename: string) => 
    axios.delete(`${API_BASE}/images/${className}/${filename}`),
  moveImage: (filename: string, sourceClass: string, destClass: string) => 
    axios.post(`${API_BASE}/images/move`, { filename, source_class: sourceClass, dest_class: destClass }),
  cropImage: (filename: string, className: string, crop: { x: number, y: number, width: number, height: number }) => 
    axios.post(`${API_BASE}/images/crop`, { filename, class_name: className, ...crop }),
  getStats: () => axios.get(`${API_BASE}/stats`),
};
