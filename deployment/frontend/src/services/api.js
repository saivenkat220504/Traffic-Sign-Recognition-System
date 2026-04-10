import axios from 'axios';

const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8081';
const API_KEY  = process.env.REACT_APP_API_KEY  || 'dev-key-123';

const http = axios.create({
  baseURL: BASE_URL,
  headers: { 'X-API-Key': API_KEY },
});

/** POST image file → prediction result */
export const predictImage = async (file) => {
  const form = new FormData();
  form.append('image', file);
  const { data } = await http.post('/api/traffic-signs/recognize', form);
  return data;
};

/** POST base64 webcam frame → prediction result */
export const predictBase64 = async (b64) => {
  const clean = b64.replace(/^data:image\/[a-z]+;base64,/, '');
  const { data } = await http.post('/api/traffic-signs/recognize-base64', { image: clean });
  return data;
};

/** GET paginated history */
export const getHistory = async (page = 0, size = 20) => {
  const { data } = await http.get('/api/traffic-signs/history', { params: { page, size } });
  return data;
};

/** GET dashboard metrics */
export const getMetrics = async () => {
  const { data } = await http.get('/api/traffic-signs/metrics');
  return data;
};

/** GET health status */
export const healthCheck = async () => {
  const { data } = await http.get('/api/traffic-signs/health');
  return data;
};
