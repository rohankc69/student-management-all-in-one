import { Code, Cpu, Database, Lock, Zap, GitBranch } from 'lucide-react';

const TechnicalDocs = () => {
  return (
    <div>
      <h1 className="text-4xl font-bold text-gray-800 mb-2">Technical Documentation</h1>
      <p className="text-gray-600 mb-8">Comprehensive technical details about the AI prediction system</p>

      {/* Architecture Overview */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <GitBranch className="w-8 h-8 mr-3 text-primary-500" />
          System Architecture
        </h2>

        <div className="space-y-6">
          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">📦 Technology Stack</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-bold text-gray-800 mb-2">Frontend</h4>
                <ul className="space-y-1 text-gray-600 text-sm">
                  <li>• React 18.2.0 - UI framework</li>
                  <li>• React Router 6.20.0 - Navigation</li>
                  <li>• Tailwind CSS 3.3.6 - Styling</li>
                  <li>• Chart.js 4.4.0 - Visualizations</li>
                  <li>• Vite 5.0.8 - Build tool</li>
                  <li>• Axios 1.6.2 - HTTP client</li>
                </ul>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-bold text-gray-800 mb-2">Backend</h4>
                <ul className="space-y-1 text-gray-600 text-sm">
                  <li>• Flask 3.0+ - Web framework</li>
                  <li>• Django 5.2.7 - Full stack framework</li>
                  <li>• PostgreSQL - Primary database</li>
                  <li>• Redis - Caching & queuing</li>
                  <li>• Celery - Task processing</li>
                </ul>
              </div>
            </div>
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">🏗️ Architecture Layers</h3>
            <div className="space-y-4">
              <div className="border-l-4 border-primary-500 pl-4">
                <h4 className="font-bold text-gray-800">Presentation Layer</h4>
                <p className="text-gray-600 text-sm">
                  React-based SPA with responsive design, real-time updates, and interactive visualizations
                </p>
              </div>
              <div className="border-l-4 border-green-500 pl-4">
                <h4 className="font-bold text-gray-800">API Layer</h4>
                <p className="text-gray-600 text-sm">
                  RESTful API endpoints with Flask, JWT authentication, and rate limiting
                </p>
              </div>
              <div className="border-l-4 border-blue-500 pl-4">
                <h4 className="font-bold text-gray-800">Business Logic Layer</h4>
                <p className="text-gray-600 text-sm">
                  Prediction engine, data validation, feature engineering, and model management
                </p>
              </div>
              <div className="border-l-4 border-purple-500 pl-4">
                <h4 className="font-bold text-gray-800">Data Layer</h4>
                <p className="text-gray-600 text-sm">
                  PostgreSQL for structured data, encrypted storage, audit logging, and backups
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Machine Learning Details */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Cpu className="w-8 h-8 mr-3 text-primary-500" />
          Machine Learning Engine
        </h2>

        <div className="space-y-6">
          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">🧠 Model Architecture</h3>
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-bold text-gray-800 mb-2">Ensemble Configuration</h4>
              <ul className="space-y-2 text-gray-600 text-sm ml-4">
                <li>
                  <strong>Random Forest Regressor</strong>
                  <ul className="ml-4 mt-1 space-y-1">
                    <li>• 100 trees with max depth of 20</li>
                    <li>• Min samples split: 5</li>
                    <li>• Bootstrap sampling enabled</li>
                  </ul>
                </li>
                <li>
                  <strong>Gradient Boosting Regressor</strong>
                  <ul className="ml-4 mt-1 space-y-1">
                    <li>• Learning rate: 0.1</li>
                    <li>• 100 estimators</li>
                    <li>• Max depth: 5</li>
                  </ul>
                </li>
                <li>
                  <strong>XGBoost Regressor</strong>
                  <ul className="ml-4 mt-1 space-y-1">
                    <li>• Optimized hyperparameters</li>
                    <li>• L1/L2 regularization</li>
                    <li>• Early stopping enabled</li>
                  </ul>
                </li>
              </ul>
            </div>
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">📊 Feature Engineering</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-100">
                    <th className="text-left p-2">Feature</th>
                    <th className="text-left p-2">Type</th>
                    <th className="text-left p-2">Range</th>
                    <th className="text-left p-2">Importance</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="border-b">
                    <td className="p-2">Attendance Rate</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-100%</td>
                    <td className="p-2">⭐⭐⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Study Hours/Week</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-100</td>
                    <td className="p-2">⭐⭐⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Previous Grade</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-100%</td>
                    <td className="p-2">⭐⭐⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Participation Score</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-100</td>
                    <td className="p-2">⭐⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Assignment Completion</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-100%</td>
                    <td className="p-2">⭐⭐⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Quiz Average</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-100%</td>
                    <td className="p-2">⭐⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Extracurricular Hours</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-50</td>
                    <td className="p-2">⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Family Support</td>
                    <td className="p-2">Ordinal</td>
                    <td className="p-2">1-10</td>
                    <td className="p-2">⭐⭐⭐</td>
                  </tr>
                  <tr className="border-b">
                    <td className="p-2">Sleep Hours</td>
                    <td className="p-2">Continuous</td>
                    <td className="p-2">0-24</td>
                    <td className="p-2">⭐⭐</td>
                  </tr>
                  <tr>
                    <td className="p-2">Internet Access</td>
                    <td className="p-2">Binary</td>
                    <td className="p-2">0-1</td>
                    <td className="p-2">⭐⭐</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">🎯 Training Pipeline</h3>
            <div className="space-y-3">
              <div className="flex items-start">
                <div className="bg-primary-500 text-white rounded-full w-8 h-8 flex items-center justify-center mr-3 flex-shrink-0">
                  1
                </div>
                <div>
                  <h4 className="font-bold text-gray-800">Data Collection & Validation</h4>
                  <p className="text-gray-600 text-sm">
                    Historical student records are collected, validated for quality, and checked for outliers
                  </p>
                </div>
              </div>
              <div className="flex items-start">
                <div className="bg-primary-500 text-white rounded-full w-8 h-8 flex items-center justify-center mr-3 flex-shrink-0">
                  2
                </div>
                <div>
                  <h4 className="font-bold text-gray-800">Preprocessing & Feature Engineering</h4>
                  <p className="text-gray-600 text-sm">
                    Data is normalized, missing values handled, and features engineered for optimal performance
                  </p>
                </div>
              </div>
              <div className="flex items-start">
                <div className="bg-primary-500 text-white rounded-full w-8 h-8 flex items-center justify-center mr-3 flex-shrink-0">
                  3
                </div>
                <div>
                  <h4 className="font-bold text-gray-800">Model Training & Validation</h4>
                  <p className="text-gray-600 text-sm">
                    Multiple models trained with 5-fold cross-validation and hyperparameter tuning
                  </p>
                </div>
              </div>
              <div className="flex items-start">
                <div className="bg-primary-500 text-white rounded-full w-8 h-8 flex items-center justify-center mr-3 flex-shrink-0">
                  4
                </div>
                <div>
                  <h4 className="font-bold text-gray-800">Ensemble Creation</h4>
                  <p className="text-gray-600 text-sm">
                    Best-performing models combined into weighted ensemble for improved accuracy
                  </p>
                </div>
              </div>
              <div className="flex items-start">
                <div className="bg-primary-500 text-white rounded-full w-8 h-8 flex items-center justify-center mr-3 flex-shrink-0">
                  5
                </div>
                <div>
                  <h4 className="font-bold text-gray-800">Testing & Deployment</h4>
                  <p className="text-gray-600 text-sm">
                    Final model tested on holdout set, validated for fairness, and deployed to production
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* API Documentation */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Code className="w-8 h-8 mr-3 text-primary-500" />
          API Endpoints
        </h2>

        <div className="space-y-6">
          {/* Test Accuracy */}
          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center mb-3">
              <span className="bg-green-500 text-white px-3 py-1 rounded font-mono text-sm mr-3">
                POST
              </span>
              <code className="text-gray-800 font-mono">/api/test-accuracy</code>
            </div>
            <p className="text-gray-600 mb-3">Test model accuracy with custom configuration</p>
            <div className="bg-gray-50 rounded p-3 mb-3">
              <h4 className="font-bold text-sm text-gray-800 mb-2">Request Body:</h4>
              <pre className="text-xs overflow-x-auto">
{`{
  "sample_size": 100,
  "random_state": 42,
  "test_size": 0.2
}`}
              </pre>
            </div>
            <div className="bg-gray-50 rounded p-3">
              <h4 className="font-bold text-sm text-gray-800 mb-2">Response:</h4>
              <pre className="text-xs overflow-x-auto">
{`{
  "accuracy": 93.1,
  "mae": 3.2,
  "rmse": 4.5,
  "r2_score": 0.89,
  "feature_importance": [...],
  "error_analysis": [...]
}`}
              </pre>
            </div>
          </div>

          {/* Predict Single */}
          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center mb-3">
              <span className="bg-green-500 text-white px-3 py-1 rounded font-mono text-sm mr-3">
                POST
              </span>
              <code className="text-gray-800 font-mono">/api/predict-single</code>
            </div>
            <p className="text-gray-600 mb-3">Predict grade for a single student</p>
            <div className="bg-gray-50 rounded p-3 mb-3">
              <h4 className="font-bold text-sm text-gray-800 mb-2">Request Body:</h4>
              <pre className="text-xs overflow-x-auto">
{`{
  "attendance_rate": 85,
  "study_hours_per_week": 15,
  "previous_grade": 75,
  "participation_score": 70,
  "assignment_completion": 80,
  "quiz_average": 75,
  "extracurricular_hours": 5,
  "family_support_score": 8,
  "sleep_hours_per_night": 7,
  "internet_access": 1
}`}
              </pre>
            </div>
            <div className="bg-gray-50 rounded p-3">
              <h4 className="font-bold text-sm text-gray-800 mb-2">Response:</h4>
              <pre className="text-xs overflow-x-auto">
{`{
  "predicted_grade": 78.5,
  "confidence": 88.2,
  "feature_impact": [...],
  "grade_letter": "C+"
}`}
              </pre>
            </div>
          </div>

          {/* Model Stats */}
          <div className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-center mb-3">
              <span className="bg-blue-500 text-white px-3 py-1 rounded font-mono text-sm mr-3">
                GET
              </span>
              <code className="text-gray-800 font-mono">/api/model-stats</code>
            </div>
            <p className="text-gray-600 mb-3">Get model information and statistics</p>
            <div className="bg-gray-50 rounded p-3">
              <h4 className="font-bold text-sm text-gray-800 mb-2">Response:</h4>
              <pre className="text-xs overflow-x-auto">
{`{
  "accuracy": "93.1%",
  "sample_size": "100",
  "features": "10",
  "mean_error": "±3.2",
  "model_type": "Ensemble",
  "last_updated": "2024-01-15"
}`}
              </pre>
            </div>
          </div>
        </div>
      </div>

      {/* Security */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Lock className="w-8 h-8 mr-3 text-primary-500" />
          Security Features
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="text-lg font-semibold text-gray-800 mb-3">🔐 Authentication</h3>
            <ul className="space-y-2 text-gray-600 text-sm">
              <li>• JWT-based authentication</li>
              <li>• 15-minute access tokens</li>
              <li>• 8-hour refresh tokens</li>
              <li>• Two-factor authentication (2FA)</li>
              <li>• Session management</li>
            </ul>
          </div>

          <div>
            <h3 className="text-lg font-semibold text-gray-800 mb-3">🛡️ Data Protection</h3>
            <ul className="space-y-2 text-gray-600 text-sm">
              <li>• AES-256 encryption at rest</li>
              <li>• TLS 1.3 in transit</li>
              <li>• Field-level encryption</li>
              <li>• Key rotation policies</li>
              <li>• Secure deletion</li>
            </ul>
          </div>

          <div>
            <h3 className="text-lg font-semibold text-gray-800 mb-3">👥 Access Control</h3>
            <ul className="space-y-2 text-gray-600 text-sm">
              <li>• Role-Based Access Control (RBAC)</li>
              <li>• Attribute-Based Access Control (ABAC)</li>
              <li>• Least privilege principle</li>
              <li>• Multi-tenancy isolation</li>
              <li>• Row-level security</li>
            </ul>
          </div>

          <div>
            <h3 className="text-lg font-semibold text-gray-800 mb-3">📝 Audit & Compliance</h3>
            <ul className="space-y-2 text-gray-600 text-sm">
              <li>• Tamper-evident audit logs</li>
              <li>• FERPA compliance</li>
              <li>• GDPR compliance</li>
              <li>• Consent management</li>
              <li>• Data retention policies</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Performance */}
      <div className="bg-white rounded-lg shadow-md p-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-6 flex items-center">
          <Zap className="w-8 h-8 mr-3 text-primary-500" />
          Performance & Scalability
        </h2>

        <div className="space-y-6">
          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">⚡ Performance Metrics</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-3xl font-bold text-primary-500 mb-1">
                  &lt;100ms
                </div>
                <div className="text-gray-600 text-sm">Average prediction time</div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-3xl font-bold text-green-500 mb-1">1000+</div>
                <div className="text-gray-600 text-sm">Predictions per second</div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-3xl font-bold text-blue-500 mb-1">99.9%</div>
                <div className="text-gray-600 text-sm">System uptime</div>
              </div>
            </div>
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">📈 Scalability Features</h3>
            <ul className="space-y-2 text-gray-600">
              <li>• Horizontal scaling with load balancing</li>
              <li>• Redis caching for frequently accessed data</li>
              <li>• Asynchronous task processing with Celery</li>
              <li>• Database connection pooling</li>
              <li>• CDN for static assets</li>
              <li>• Model versioning and A/B testing</li>
            </ul>
          </div>

          <div>
            <h3 className="text-xl font-semibold text-gray-800 mb-3">🔍 Monitoring</h3>
            <ul className="space-y-2 text-gray-600">
              <li>• Real-time performance metrics</li>
              <li>• Model drift detection</li>
              <li>• Error tracking and alerting</li>
              <li>• Usage analytics</li>
              <li>• Health checks and status pages</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TechnicalDocs;
