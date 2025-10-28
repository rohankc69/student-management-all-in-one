import { useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, ArcElement } from 'chart.js';
import { Bar, Doughnut, Scatter } from 'react-chartjs-2';
import { testAccuracy } from '../services/api';
import StatCard from '../components/StatCard';
import { Target, AlertCircle, TrendingUp, Activity } from 'lucide-react';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, ArcElement);

const AccuracyTest = () => {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [config, setConfig] = useState({
    sampleSize: 100,
    randomState: 42,
    testSize: 0.2,
  });

  const handleTest = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await testAccuracy(config.sampleSize, config.randomState, config.testSize);
      setResults(data);
    } catch (error) {
      console.error('Error testing accuracy:', error);
      alert('Error testing accuracy. Please ensure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const featureImportanceData = results ? {
    labels: results.feature_importance.map(f => f.feature),
    datasets: [
      {
        label: 'Importance Score',
        data: results.feature_importance.map(f => f.importance),
        backgroundColor: 'rgba(14, 165, 233, 0.8)',
      },
    ],
  } : null;

  const errorDistributionData = results ? {
    labels: ['< 2 points', '2-5 points', '5-10 points', '> 10 points'],
    datasets: [
      {
        label: 'Number of Predictions',
        data: [
          results.error_analysis.filter(e => Math.abs(e.error) < 2).length,
          results.error_analysis.filter(e => Math.abs(e.error) >= 2 && Math.abs(e.error) < 5).length,
          results.error_analysis.filter(e => Math.abs(e.error) >= 5 && Math.abs(e.error) < 10).length,
          results.error_analysis.filter(e => Math.abs(e.error) >= 10).length,
        ],
        backgroundColor: [
          'rgba(34, 197, 94, 0.8)',
          'rgba(234, 179, 8, 0.8)',
          'rgba(249, 115, 22, 0.8)',
          'rgba(239, 68, 68, 0.8)',
        ],
      },
    ],
  } : null;

  const scatterData = results ? {
    datasets: [
      {
        label: 'Predictions',
        data: results.error_analysis.map(e => ({ x: e.actual, y: e.predicted })),
        backgroundColor: 'rgba(14, 165, 233, 0.5)',
      },
    ],
  } : null;

  return (
    <div>
      <h1 className="text-4xl font-bold text-gray-800 mb-2">Accuracy Testing</h1>
      <p className="text-gray-600 mb-8">Test the model's prediction accuracy with various configurations</p>

      {/* Test Configuration */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Test Configuration</h2>
        <form onSubmit={handleTest} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Sample Size
              </label>
              <input
                type="number"
                min="50"
                max="10000"
                value={config.sampleSize}
                onChange={(e) => setConfig({ ...config, sampleSize: parseInt(e.target.value) })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Random State
              </label>
              <input
                type="number"
                min="0"
                value={config.randomState}
                onChange={(e) => setConfig({ ...config, randomState: parseInt(e.target.value) })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Test Size (%)
              </label>
              <input
                type="number"
                min="10"
                max="50"
                value={config.testSize * 100}
                onChange={(e) => setConfig({ ...config, testSize: parseFloat(e.target.value) / 100 })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-primary-500 text-white py-3 rounded-lg hover:bg-primary-600 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed font-semibold"
          >
            {loading ? 'Testing...' : 'Run Accuracy Test'}
          </button>
        </form>
      </div>

      {/* Results */}
      {results && (
        <>
          {/* Metrics Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <StatCard
              title="Accuracy"
              value={`${results.accuracy.toFixed(2)}%`}
              subtitle="Overall Performance"
              icon={Target}
              color="primary"
            />
            <StatCard
              title="MAE"
              value={results.mae.toFixed(2)}
              subtitle="Mean Absolute Error"
              icon={AlertCircle}
              color="green"
            />
            <StatCard
              title="RMSE"
              value={results.rmse.toFixed(2)}
              subtitle="Root Mean Squared Error"
              icon={TrendingUp}
              color="blue"
            />
            <StatCard
              title="R² Score"
              value={results.r2_score.toFixed(3)}
              subtitle="Coefficient of Determination"
              icon={Activity}
              color="purple"
            />
          </div>

          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-4">Feature Importance</h2>
              <div className="h-80">
                <Bar
                  data={featureImportanceData}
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

            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-4">Error Distribution</h2>
              <div className="h-80">
                <Doughnut
                  data={errorDistributionData}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: {
                        position: 'bottom',
                      },
                    },
                  }}
                />
              </div>
            </div>
          </div>

          {/* Scatter Plot */}
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Predictions vs Actual</h2>
            <div className="h-96">
              <Scatter
                data={scatterData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  plugins: {
                    legend: {
                      display: false,
                    },
                  },
                  scales: {
                    x: {
                      title: {
                        display: true,
                        text: 'Actual Grade',
                      },
                      min: 0,
                      max: 100,
                    },
                    y: {
                      title: {
                        display: true,
                        text: 'Predicted Grade',
                      },
                      min: 0,
                      max: 100,
                    },
                  },
                }}
              />
            </div>
          </div>

          {/* Best and Worst Predictions */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-green-600 mb-4">Best Predictions</h2>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b">
                      <th className="text-left py-2">Actual</th>
                      <th className="text-left py-2">Predicted</th>
                      <th className="text-left py-2">Error</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.error_analysis
                      .sort((a, b) => Math.abs(a.error) - Math.abs(b.error))
                      .slice(0, 5)
                      .map((item, idx) => (
                        <tr key={idx} className="border-b">
                          <td className="py-2">{item.actual.toFixed(1)}</td>
                          <td className="py-2">{item.predicted.toFixed(1)}</td>
                          <td className="py-2 text-green-600">{Math.abs(item.error).toFixed(2)}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-red-600 mb-4">Worst Predictions</h2>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b">
                      <th className="text-left py-2">Actual</th>
                      <th className="text-left py-2">Predicted</th>
                      <th className="text-left py-2">Error</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.error_analysis
                      .sort((a, b) => Math.abs(b.error) - Math.abs(a.error))
                      .slice(0, 5)
                      .map((item, idx) => (
                        <tr key={idx} className="border-b">
                          <td className="py-2">{item.actual.toFixed(1)}</td>
                          <td className="py-2">{item.predicted.toFixed(1)}</td>
                          <td className="py-2 text-red-600">{Math.abs(item.error).toFixed(2)}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Interpretation Guide */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mt-8">
            <h3 className="text-xl font-bold text-blue-900 mb-3">📊 How to Interpret Results</h3>
            <ul className="space-y-2 text-blue-800">
              <li><strong>Accuracy:</strong> Percentage of predictions within ±5 points of actual grade</li>
              <li><strong>MAE:</strong> Average absolute difference between predicted and actual grades (lower is better)</li>
              <li><strong>RMSE:</strong> Square root of average squared errors, penalizes large errors (lower is better)</li>
              <li><strong>R² Score:</strong> How well the model explains variance in grades (1.0 is perfect)</li>
              <li><strong>Feature Importance:</strong> Which factors most influence grade predictions</li>
              <li><strong>Error Distribution:</strong> How prediction errors are distributed across ranges</li>
            </ul>
          </div>
        </>
      )}
    </div>
  );
};

export default AccuracyTest;
