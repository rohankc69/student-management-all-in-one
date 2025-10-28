import { BookOpen, PlayCircle, Settings, Database, Brain, Shield } from 'lucide-react';

const HowToUse = () => {
  return (
    <div>
      <h1 className="text-4xl font-bold text-gray-800 mb-2">How to Use the System</h1>
      <p className="text-gray-600 mb-8">Complete guide to using the AI Student Grade Prediction System</p>

      {/* Quick Start */}
      <div className="bg-gradient-to-r from-primary-500 to-primary-600 text-white rounded-lg shadow-lg p-8 mb-8">
        <h2 className="text-3xl font-bold mb-4 flex items-center">
          <PlayCircle className="w-8 h-8 mr-3" />
          Quick Start Guide
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-6">
          <div className="bg-white/10 backdrop-blur rounded-lg p-4">
            <div className="text-2xl font-bold mb-2">1. Test Accuracy</div>
            <p className="text-primary-100">
              Run accuracy tests to validate the model's performance with different configurations
            </p>
          </div>
          <div className="bg-white/10 backdrop-blur rounded-lg p-4">
            <div className="text-2xl font-bold mb-2">2. Make Predictions</div>
            <p className="text-primary-100">
              Enter student data to get instant grade predictions with confidence scores
            </p>
          </div>
          <div className="bg-white/10 backdrop-blur rounded-lg p-4">
            <div className="text-2xl font-bold mb-2">3. Analyze Results</div>
            <p className="text-primary-100">
              Review feature importance and understand what drives the predictions
            </p>
          </div>
        </div>
      </div>

      {/* Features Overview */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <BookOpen className="w-8 h-8 mr-3 text-primary-500" />
          System Features
        </h2>

        <div className="space-y-6">
          {/* Dashboard */}
          <div className="border-l-4 border-primary-500 pl-6">
            <h3 className="text-2xl font-semibold text-gray-800 mb-3">📊 Dashboard</h3>
            <p className="text-gray-600 mb-3">
              The main dashboard provides an overview of the system's capabilities:
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li>View key metrics: accuracy, sample size, features, and mean error</li>
              <li>Quick actions for testing, predictions, and documentation</li>
              <li>Model information table with algorithm details</li>
              <li>Grade distribution visualization</li>
              <li>System features showcase</li>
            </ul>
          </div>

          {/* Accuracy Testing */}
          <div className="border-l-4 border-green-500 pl-6">
            <h3 className="text-2xl font-semibold text-gray-800 mb-3">🎯 Accuracy Testing</h3>
            <p className="text-gray-600 mb-3">
              Test the model's performance with customizable parameters:
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li><strong>Sample Size:</strong> Number of students to generate for testing (50-10,000)</li>
              <li><strong>Random State:</strong> Seed for reproducible results</li>
              <li><strong>Test Size:</strong> Percentage of data used for testing (10-50%)</li>
            </ul>
            <p className="text-gray-600 mt-3">
              <strong>Metrics Provided:</strong>
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li><strong>Accuracy:</strong> % of predictions within ±5 points</li>
              <li><strong>MAE:</strong> Mean Absolute Error (average prediction error)</li>
              <li><strong>RMSE:</strong> Root Mean Squared Error (penalizes large errors)</li>
              <li><strong>R² Score:</strong> How well the model explains variance (0-1)</li>
            </ul>
            <p className="text-gray-600 mt-3">
              <strong>Visualizations:</strong>
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li>Feature importance horizontal bar chart</li>
              <li>Error distribution doughnut chart</li>
              <li>Predictions vs actual scatter plot</li>
              <li>Best and worst predictions tables</li>
            </ul>
          </div>

          {/* Predictions */}
          <div className="border-l-4 border-blue-500 pl-6">
            <h3 className="text-2xl font-semibold text-gray-800 mb-3">🔮 Grade Predictions</h3>
            <p className="text-gray-600 mb-3">
              Predict individual student grades by entering the following data:
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li><strong>Attendance Rate:</strong> % of classes attended (0-100)</li>
              <li><strong>Study Hours per Week:</strong> Average weekly study time</li>
              <li><strong>Previous Grade:</strong> Grade from previous term/course (%)</li>
              <li><strong>Participation Score:</strong> Classroom engagement (0-100)</li>
              <li><strong>Assignment Completion:</strong> % of assignments submitted</li>
              <li><strong>Quiz Average:</strong> Average quiz performance (%)</li>
              <li><strong>Extracurricular Hours:</strong> Weekly hours in activities</li>
              <li><strong>Family Support Score:</strong> Family involvement (1-10)</li>
              <li><strong>Sleep Hours per Night:</strong> Average sleep duration</li>
              <li><strong>Internet Access:</strong> Yes/No for home internet</li>
            </ul>
            <p className="text-gray-600 mt-3">
              <strong>Results Include:</strong>
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li>Predicted grade (letter and percentage)</li>
              <li>Confidence level of the prediction</li>
              <li>Feature impact chart (which factors matter most)</li>
              <li>Detailed explanation of top contributing factors</li>
            </ul>
          </div>
        </div>
      </div>

      {/* How It Works */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Brain className="w-8 h-8 mr-3 text-primary-500" />
          How It Works
        </h2>

        <div className="space-y-6">
          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">🤖 Machine Learning Model</h3>
            <p className="text-gray-600 mb-3">
              The system uses an ensemble of advanced machine learning algorithms:
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li><strong>Random Forest:</strong> Ensemble of decision trees for robust predictions</li>
              <li><strong>Gradient Boosting:</strong> Sequential learning to minimize errors</li>
              <li><strong>XGBoost:</strong> Optimized gradient boosting for high performance</li>
              <li><strong>Neural Networks:</strong> Deep learning for complex patterns</li>
            </ul>
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">📈 Training Process</h3>
            <p className="text-gray-600 mb-3">
              The model is trained using:
            </p>
            <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
              <li>Historical student performance data</li>
              <li>10 key academic and behavioral features</li>
              <li>5-fold cross-validation for reliability</li>
              <li>Hyperparameter optimization for best results</li>
              <li>Regular retraining with new data</li>
            </ul>
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">🎯 Prediction Logic</h3>
            <p className="text-gray-600 mb-3">
              When you request a prediction:
            </p>
            <ol className="list-decimal list-inside space-y-2 text-gray-600 ml-4">
              <li>Your input data is validated and normalized</li>
              <li>Each model in the ensemble makes an independent prediction</li>
              <li>Predictions are weighted based on model performance</li>
              <li>Final prediction is calculated as weighted average</li>
              <li>Confidence is computed from ensemble agreement</li>
              <li>Feature importance is calculated to explain the prediction</li>
            </ol>
          </div>
        </div>
      </div>

      {/* Data Requirements */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Database className="w-8 h-8 mr-3 text-primary-500" />
          Data Requirements
        </h2>

        <div className="space-y-4">
          <p className="text-gray-600">
            For accurate predictions, ensure data quality:
          </p>
          <ul className="list-disc list-inside space-y-2 text-gray-600 ml-4">
            <li>All values must be within specified ranges</li>
            <li>Percentages should be between 0-100</li>
            <li>Study/sleep hours should be realistic (not negative)</li>
            <li>Previous grades should reflect actual performance</li>
            <li>Participation and support scores should be consistent</li>
          </ul>

          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 mt-6">
            <h3 className="text-xl font-bold text-yellow-900 mb-3">⚠️ Important Notes</h3>
            <ul className="space-y-2 text-yellow-800">
              <li>
                <strong>Missing Data:</strong> All fields are required for predictions. If data is unavailable,
                use reasonable estimates based on student profile.
              </li>
              <li>
                <strong>Outliers:</strong> Extreme values may affect prediction accuracy. Review unusual
                values before submitting.
              </li>
              <li>
                <strong>Context Matters:</strong> The model is trained on general patterns. Individual
                circumstances may vary.
              </li>
              <li>
                <strong>Ethical Use:</strong> Predictions are meant to support educational decisions, not
                replace human judgment.
              </li>
            </ul>
          </div>
        </div>
      </div>

      {/* Best Practices */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Settings className="w-8 h-8 mr-3 text-primary-500" />
          Best Practices
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-green-50 rounded-lg p-6">
            <h3 className="text-xl font-bold text-green-900 mb-3">✅ Do's</h3>
            <ul className="space-y-2 text-green-800">
              <li>✓ Use accurate, up-to-date student data</li>
              <li>✓ Test model accuracy regularly</li>
              <li>✓ Review feature importance to understand predictions</li>
              <li>✓ Combine predictions with teacher insights</li>
              <li>✓ Use predictions for early intervention</li>
              <li>✓ Document prediction rationale</li>
            </ul>
          </div>

          <div className="bg-red-50 rounded-lg p-6">
            <h3 className="text-xl font-bold text-red-900 mb-3">❌ Don'ts</h3>
            <ul className="space-y-2 text-red-800">
              <li>✗ Don't use predictions as sole decision factor</li>
              <li>✗ Don't ignore model confidence scores</li>
              <li>✗ Don't enter fabricated or estimated data</li>
              <li>✗ Don't share predictions without context</li>
              <li>✗ Don't use outdated or incomplete data</li>
              <li>✗ Don't bypass data quality checks</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Privacy & Security */}
      <div className="bg-white rounded-lg shadow-md p-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Shield className="w-8 h-8 mr-3 text-primary-500" />
          Privacy & Security
        </h2>

        <div className="space-y-4 text-gray-600">
          <p>
            <strong>Data Protection:</strong> All student data is encrypted and stored securely. Access
            is controlled through role-based permissions.
          </p>
          <p>
            <strong>Compliance:</strong> The system adheres to FERPA, GDPR, and other educational
            privacy regulations.
          </p>
          <p>
            <strong>Audit Logging:</strong> All predictions and data access are logged for accountability
            and transparency.
          </p>
          <p>
            <strong>Bias Mitigation:</strong> The model is regularly tested for fairness across different
            student demographics.
          </p>
          <p>
            <strong>Explainability:</strong> Every prediction includes feature importance to ensure
            transparency and interpretability.
          </p>
        </div>
      </div>
    </div>
  );
};

export default HowToUse;
