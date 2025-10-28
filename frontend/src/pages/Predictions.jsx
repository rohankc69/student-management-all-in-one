import { useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';
import { Bar } from 'react-chartjs-2';
import { predictSingle } from '../services/api';
import { TrendingUp, AlertCircle } from 'lucide-react';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const Predictions = () => {
  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [formData, setFormData] = useState({
    attendance_rate: 85,
    study_hours_per_week: 15,
    previous_grade: 75,
    participation_score: 70,
    assignment_completion: 80,
    quiz_average: 75,
    extracurricular_hours: 5,
    family_support_score: 8,
    sleep_hours_per_night: 7,
    internet_access: 1,
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: parseFloat(value),
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await predictSingle(formData);
      setPrediction(data);
    } catch (error) {
      console.error('Error making prediction:', error);
      alert('Error making prediction. Please ensure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const getGradeColor = (grade) => {
    if (grade >= 90) return 'text-green-600';
    if (grade >= 80) return 'text-blue-600';
    if (grade >= 70) return 'text-yellow-600';
    if (grade >= 60) return 'text-orange-600';
    return 'text-red-600';
  };

  const getGradeLetter = (grade) => {
    if (grade >= 90) return 'A';
    if (grade >= 80) return 'B';
    if (grade >= 70) return 'C';
    if (grade >= 60) return 'D';
    return 'F';
  };

  const featureImpactData = prediction ? {
    labels: prediction.feature_impact.map(f => f.feature),
    datasets: [
      {
        label: 'Impact Score',
        data: prediction.feature_impact.map(f => f.impact),
        backgroundColor: 'rgba(14, 165, 233, 0.8)',
      },
    ],
  } : null;

  return (
    <div>
      <h1 className="text-4xl font-bold text-gray-800 mb-2">Grade Prediction</h1>
      <p className="text-gray-600 mb-8">Enter student data to predict their final grade</p>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Form */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Student Information</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Attendance Rate (%)
              </label>
              <input
                type="number"
                name="attendance_rate"
                min="0"
                max="100"
                step="0.1"
                value={formData.attendance_rate}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Study Hours per Week
              </label>
              <input
                type="number"
                name="study_hours_per_week"
                min="0"
                max="100"
                step="0.5"
                value={formData.study_hours_per_week}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Previous Grade (%)
              </label>
              <input
                type="number"
                name="previous_grade"
                min="0"
                max="100"
                step="0.1"
                value={formData.previous_grade}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Participation Score (0-100)
              </label>
              <input
                type="number"
                name="participation_score"
                min="0"
                max="100"
                step="1"
                value={formData.participation_score}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Assignment Completion (%)
              </label>
              <input
                type="number"
                name="assignment_completion"
                min="0"
                max="100"
                step="0.1"
                value={formData.assignment_completion}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Quiz Average (%)
              </label>
              <input
                type="number"
                name="quiz_average"
                min="0"
                max="100"
                step="0.1"
                value={formData.quiz_average}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Extracurricular Hours per Week
              </label>
              <input
                type="number"
                name="extracurricular_hours"
                min="0"
                max="50"
                step="0.5"
                value={formData.extracurricular_hours}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Family Support Score (1-10)
              </label>
              <input
                type="number"
                name="family_support_score"
                min="1"
                max="10"
                step="1"
                value={formData.family_support_score}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Sleep Hours per Night
              </label>
              <input
                type="number"
                name="sleep_hours_per_night"
                min="0"
                max="24"
                step="0.5"
                value={formData.sleep_hours_per_night}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Internet Access
              </label>
              <select
                name="internet_access"
                value={formData.internet_access}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              >
                <option value="1">Yes</option>
                <option value="0">No</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-primary-500 text-white py-3 rounded-lg hover:bg-primary-600 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed font-semibold"
            >
              {loading ? 'Predicting...' : 'Predict Grade'}
            </button>
          </form>
        </div>

        {/* Prediction Results */}
        <div className="space-y-6">
          {prediction ? (
            <>
              {/* Prediction Display */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">Prediction Result</h2>
                <div className="text-center">
                  <div className={`text-6xl font-bold mb-2 ${getGradeColor(prediction.predicted_grade)}`}>
                    {getGradeLetter(prediction.predicted_grade)}
                  </div>
                  <div className="text-4xl font-semibold text-gray-600 mb-4">
                    {prediction.predicted_grade.toFixed(1)}%
                  </div>
                  <div className="bg-gray-200 rounded-full h-4 overflow-hidden">
                    <div
                      className={`h-full ${
                        prediction.predicted_grade >= 90
                          ? 'bg-green-500'
                          : prediction.predicted_grade >= 80
                          ? 'bg-blue-500'
                          : prediction.predicted_grade >= 70
                          ? 'bg-yellow-500'
                          : prediction.predicted_grade >= 60
                          ? 'bg-orange-500'
                          : 'bg-red-500'
                      }`}
                      style={{ width: `${prediction.predicted_grade}%` }}
                    ></div>
                  </div>
                </div>
              </div>

              {/* Confidence */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">Confidence Level</h2>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-gray-600">Model Confidence</span>
                  <span className="font-semibold">{prediction.confidence.toFixed(1)}%</span>
                </div>
                <div className="bg-gray-200 rounded-full h-4 overflow-hidden">
                  <div
                    className="h-full bg-primary-500"
                    style={{ width: `${prediction.confidence}%` }}
                  ></div>
                </div>
              </div>

              {/* Feature Impact Chart */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">Feature Impact</h2>
                <div className="h-80">
                  <Bar
                    data={featureImpactData}
                    options={{
                      indexAxis: 'y',
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          display: false,
                        },
                      },
                    }}
                  />
                </div>
              </div>

              {/* Explanation */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-blue-900 mb-3 flex items-center">
                  <AlertCircle className="w-6 h-6 mr-2" />
                  What This Means
                </h3>
                <p className="text-blue-800 mb-3">
                  Based on the student's data, the model predicts a final grade of{' '}
                  <strong>{prediction.predicted_grade.toFixed(1)}%</strong> (
                  {getGradeLetter(prediction.predicted_grade)} grade).
                </p>
                <p className="text-blue-800 mb-3">
                  <strong>Top factors influencing this prediction:</strong>
                </p>
                <ul className="list-disc list-inside space-y-1 text-blue-800">
                  {prediction.feature_impact.slice(0, 5).map((item, idx) => (
                    <li key={idx}>
                      {item.feature.replace(/_/g, ' ')}: {item.impact.toFixed(2)}
                    </li>
                  ))}
                </ul>
              </div>
            </>
          ) : (
            <div className="bg-white rounded-lg shadow-md p-6 h-full flex items-center justify-center">
              <div className="text-center text-gray-400">
                <TrendingUp className="w-16 h-16 mx-auto mb-4 opacity-50" />
                <p className="text-lg">Enter student data and click "Predict Grade" to see results</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Predictions;
