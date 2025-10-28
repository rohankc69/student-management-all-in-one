import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const testAccuracy = async (sampleSize, randomState, testSize) => {
  const response = await api.post('/test-accuracy', {
    sample_size: sampleSize,
    random_state: randomState,
    test_size: testSize,
  });
  return response.data;
};

export const predictSingle = async (studentData) => {
  const response = await api.post('/predict-single', studentData);
  return response.data;
};

export const getModelStats = async () => {
  const response = await api.get('/model-stats');
  return response.data;
};

export default api;
