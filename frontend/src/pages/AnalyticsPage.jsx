import React, { useState, useEffect } from 'react';
import { 
  Scale, BookOpen, FileText, TrendingUp, Users, Calendar,
  Filter, RotateCcw, Download, Info, AlertTriangle
} from 'lucide-react';
import analyticsService from '../services/analyticsService';
import StatCard from '../components/StatCard';
import PieChartComponent from '../components/PieChartComponent';
import LineChartComponent from '../components/LineChartComponent';
import BarChartComponent from '../components/BarChartComponent';

const AnalyticsPage = () => {
  // State management
  const [loading, setLoading] = useState({
    summary: true,
    outcome: true,
    yearly: true,
    category: true,
    provision: true,
    bench: true
  });

  const [dashboardSummary, setDashboardSummary] = useState(null);
  const [outcomeData, setOutcomeData] = useState(null);
  const [yearlyData, setYearlyData] = useState([]);
  const [categoryData, setCategoryData] = useState([]);
  const [provisionData, setProvisionData] = useState({ articles: [], sections: [] });
  const [benchData, setBenchData] = useState(null);

  // Filter state
  const [filters, setFilters] = useState({
    category: '',
    year_from: '',
    year_to: '',
    case_type: ''
  });

  // Prediction state
  const [predictionForm, setPredictionForm] = useState({
    category: '',
    case_type: '',
    bench_size: 2,
    year: new Date().getFullYear(),
    articles_mentioned: [],
    sections_mentioned: []
  });
  const [predictionResult, setPredictionResult] = useState(null);
  const [predictionLoading, setPredictionLoading] = useState(false);

  const [showHelp, setShowHelp] = useState(false);

  // Load dashboard summary
  useEffect(() => {
    loadDashboardSummary();
  }, []);

  // Load analytics data when filters change
  useEffect(() => {
    loadAnalyticsData();
  }, [filters]);

  const loadDashboardSummary = async () => {
    try {
      setLoading(prev => ({ ...prev, summary: true }));
      const data = await analyticsService.getDashboardSummary();
      setDashboardSummary(data);
    } catch (error) {
      console.error('Error loading dashboard summary:', error);
    } finally {
      setLoading(prev => ({ ...prev, summary: false }));
    }
  };

  const loadAnalyticsData = async () => {
    const filterPayload = {};
    if (filters.category) filterPayload.category = filters.category;
    if (filters.year_from) filterPayload.year_from = parseInt(filters.year_from);
    if (filters.year_to) filterPayload.year_to = parseInt(filters.year_to);
    if (filters.case_type) filterPayload.case_type = filters.case_type;

    // Load outcome distribution
    try {
      setLoading(prev => ({ ...prev, outcome: true }));
      const outcome = await analyticsService.getOutcomeDistribution(filterPayload);
      setOutcomeData(outcome);
    } catch (error) {
      console.error('Error loading outcome distribution:', error);
    } finally {
      setLoading(prev => ({ ...prev, outcome: false }));
    }

    // Load yearly trend
    try {
      setLoading(prev => ({ ...prev, yearly: true }));
      const yearly = await analyticsService.getYearlyTrend(filterPayload);
      setYearlyData(yearly.yearly_data || []);
    } catch (error) {
      console.error('Error loading yearly trend:', error);
    } finally {
      setLoading(prev => ({ ...prev, yearly: false }));
    }

    // Load category statistics
    try {
      setLoading(prev => ({ ...prev, category: true }));
      const category = await analyticsService.getCategoryStatistics(filterPayload);
      setCategoryData(category.category_stats || []);
    } catch (error) {
      console.error('Error loading category statistics:', error);
    } finally {
      setLoading(prev => ({ ...prev, category: false }));
    }

    // Load provision statistics
    try {
      setLoading(prev => ({ ...prev, provision: true }));
      const articles = await analyticsService.getProvisionStatistics('article');
      const sections = await analyticsService.getProvisionStatistics('section');
      setProvisionData({
        articles: articles.top_provisions || [],
        sections: sections.top_provisions || []
      });
    } catch (error) {
      console.error('Error loading provision statistics:', error);
    } finally {
      setLoading(prev => ({ ...prev, provision: false }));
    }

    // Load bench statistics
    try {
      setLoading(prev => ({ ...prev, bench: true }));
      const bench = await analyticsService.getBenchStatistics();
      setBenchData(bench);
    } catch (error) {
      console.error('Error loading bench statistics:', error);
    } finally {
      setLoading(prev => ({ ...prev, bench: false }));
    }
  };

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({ ...prev, [name]: value }));
  };

  const resetFilters = () => {
    setFilters({
      category: '',
      year_from: '',
      year_to: '',
      case_type: ''
    });
  };

  const handlePredictionSubmit = async (e) => {
    e.preventDefault();
    
    try {
      setPredictionLoading(true);
      const result = await analyticsService.predictOutcome(predictionForm);
      setPredictionResult(result);
    } catch (error) {
      console.error('Error predicting outcome:', error);
      alert('Error predicting outcome. Please try again.');
    } finally {
      setPredictionLoading(false);
    }
  };

  // Transform data for charts
  const getOutcomeChartData = () => {
    if (!outcomeData?.distribution) return [];
    return Object.entries(outcomeData.distribution).map(([name, data]) => ({
      name: name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
      value: data.count
    }));
  };

  const getYearlyChartData = () => {
    return yearlyData.map(item => ({
      year: item.year,
      value: item.total_cases,
      ...item.outcome_breakdown
    }));
  };

  const getCategoryChartData = () => {
    return categoryData.map(item => ({
      name: item.category,
      value: item.total_cases,
      successRate: item.success_rate
    }));
  };

  const getBenchSizeChartData = () => {
    if (!benchData?.bench_size_distribution) return [];
    return Object.entries(benchData.bench_size_distribution)
      .map(([size, count]) => ({
        name: `${size}-Judge Bench`,
        value: count
      }))
      .sort((a, b) => parseInt(a.name) - parseInt(b.name));
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Analytics Dashboard</h1>
          <p className="text-gray-600">Insights and patterns from Supreme Court decisions</p>
        </div>

        {/* Help Section */}
        {showHelp && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-6">
            <div className="flex justify-between items-start mb-4">
              <h3 className="text-lg font-semibold text-blue-900">How to Read This Dashboard</h3>
              <button 
                onClick={() => setShowHelp(false)}
                className="text-blue-600 hover:text-blue-800"
              >
                ✕
              </button>
            </div>
            <div className="space-y-3 text-sm text-blue-900">
              <div>
                <strong>Decision Outcomes:</strong> "Appeal allowed" means the appeal was accepted in favor of the appellant. 
                "Appeal dismissed" means the lower court's decision was upheld.
              </div>
              <div>
                <strong>Success Rate:</strong> Calculated as (appeals allowed ÷ total appeals × 100). 
                This shows the percentage of favorable outcomes.
              </div>
              <div>
                <strong>Bench Size:</strong> Constitutional matters are typically handled by larger benches (5+ judges), 
                while regular appeals are heard by 2-judge benches.
              </div>
              <div>
                <strong>Data Limitations:</strong> This dashboard analyzes a sample of Supreme Court cases. 
                The insights are for research purposes and may not represent all SC decisions.
              </div>
            </div>
          </div>
        )}

        {/* Filter Panel */}
        <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200 mb-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center">
              <Filter size={20} className="text-gray-600 mr-2" />
              <h3 className="text-lg font-semibold text-gray-800">Filters</h3>
            </div>
            <button
              onClick={() => setShowHelp(!showHelp)}
              className="text-blue-600 hover:text-blue-800 flex items-center text-sm"
            >
              <Info size={16} className="mr-1" />
              Help
            </button>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
              <select
                name="category"
                value={filters.category}
                onChange={handleFilterChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">All Categories</option>
                <option value="Criminal">Criminal</option>
                <option value="Civil">Civil</option>
                <option value="Constitutional">Constitutional</option>
                <option value="Service">Service</option>
                <option value="Tax">Tax</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">From Year</label>
              <input
                type="number"
                name="year_from"
                value={filters.year_from}
                onChange={handleFilterChange}
                placeholder="e.g., 2015"
                min="2000"
                max="2024"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">To Year</label>
              <input
                type="number"
                name="year_to"
                value={filters.year_to}
                onChange={handleFilterChange}
                placeholder="e.g., 2020"
                min="2000"
                max="2024"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Case Type</label>
              <input
                type="text"
                name="case_type"
                value={filters.case_type}
                onChange={handleFilterChange}
                placeholder="e.g., Criminal Appeal"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div className="flex gap-2 mt-4">
            <button
              onClick={resetFilters}
              className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 transition-colors flex items-center"
            >
              <RotateCcw size={16} className="mr-2" />
              Reset Filters
            </button>
          </div>
        </div>

        {/* Overview Statistics */}
        {!loading.summary && dashboardSummary && (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-6">
            <StatCard
              title="Total Cases"
              value={outcomeData?.total_cases || dashboardSummary.total_cases}
              icon={Scale}
              color="blue"
            />
            <StatCard
              title="Most Cited Article"
              value={dashboardSummary.most_cited_article}
              icon={BookOpen}
              color="green"
            />
            <StatCard
              title="Most Cited Section"
              value={dashboardSummary.most_cited_section}
              icon={FileText}
              color="purple"
            />
            <StatCard
              title="Avg Bench Size"
              value={dashboardSummary.avg_bench_size}
              icon={Users}
              color="indigo"
            />
            <StatCard
              title="Most Active Year"
              value={dashboardSummary.most_active_year}
              icon={Calendar}
              color="yellow"
            />
            <StatCard
              title="Articles Cited"
              value={dashboardSummary.total_articles_cited}
              icon={BookOpen}
              color="blue"
            />
          </div>
        )}

        {/* Outcome Distribution & Yearly Trend */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <div>
            {loading.outcome ? (
              <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200 h-96 flex items-center justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
            ) : (
              <PieChartComponent
                data={getOutcomeChartData()}
                title="Decision Outcomes"
              />
            )}
          </div>

          <div>
            {loading.yearly ? (
              <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200 h-96 flex items-center justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
            ) : (
              <LineChartComponent
                data={getYearlyChartData()}
                title="Cases Over Time"
                xAxisLabel="Year"
                yAxisLabel="Number of Cases"
                dataKey="value"
              />
            )}
          </div>
        </div>

        {/* Category Analysis */}
        <div className="mb-6">
          {loading.category ? (
            <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200 h-96 flex items-center justify-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            </div>
          ) : (
            <BarChartComponent
              data={getCategoryChartData()}
              title="Cases by Category"
              layout="vertical"
              dataKey="value"
            />
          )}
        </div>

        {/* Provision Statistics */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Top Articles */}
          <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">Most Cited Constitutional Articles</h3>
            {loading.provision ? (
              <div className="h-64 flex items-center justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
            ) : (
              <div className="space-y-3">
                {provisionData.articles.slice(0, 10).map((article, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                    <div className="flex items-center flex-1">
                      <span className="text-sm font-semibold text-gray-500 mr-3">{index + 1}.</span>
                      <span className="font-medium text-gray-900">{article.provision}</span>
                      <span className="ml-3 px-2 py-1 bg-blue-100 text-blue-800 text-xs font-semibold rounded">
                        {article.cases_count} cases
                      </span>
                    </div>
                    <div className="text-sm text-gray-600">
                      {article.success_rate}% success
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Top Sections */}
          <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">Most Cited Legal Sections</h3>
            {loading.provision ? (
              <div className="h-64 flex items-center justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
            ) : (
              <div className="space-y-3">
                {provisionData.sections.slice(0, 10).map((section, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                    <div className="flex items-center flex-1">
                      <span className="text-sm font-semibold text-gray-500 mr-3">{index + 1}.</span>
                      <span className="font-medium text-gray-900">{section.provision}</span>
                      <span className="ml-3 px-2 py-1 bg-purple-100 text-purple-800 text-xs font-semibold rounded">
                        {section.cases_count} cases
                      </span>
                    </div>
                    <div className="text-sm text-gray-600">
                      {section.success_rate}% success
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Bench Statistics */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Bench Size Distribution */}
          <div>
            {loading.bench ? (
              <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200 h-96 flex items-center justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
            ) : (
              <BarChartComponent
                data={getBenchSizeChartData()}
                title="Bench Size Distribution"
                layout="vertical"
                dataKey="value"
              />
            )}
          </div>

          {/* Most Frequent Judges */}
          <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">Most Frequent Judges</h3>
            {loading.bench ? (
              <div className="h-96 flex items-center justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
            ) : benchData?.most_frequent_judges ? (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="bg-gray-50 border-b border-gray-200">
                      <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Rank</th>
                      <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase">Judge Name</th>
                      <th className="px-4 py-3 text-right text-xs font-semibold text-gray-600 uppercase">Cases</th>
                    </tr>
                  </thead>
                  <tbody>
                    {benchData.most_frequent_judges.map((judge, index) => (
                      <tr key={index} className="border-b border-gray-100 hover:bg-gray-50">
                        <td className="px-4 py-3 text-sm text-gray-600">{index + 1}</td>
                        <td className="px-4 py-3 text-sm font-medium text-gray-900">{judge.judge_name}</td>
                        <td className="px-4 py-3 text-sm text-gray-600 text-right">{judge.cases_count}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="h-96 flex items-center justify-center text-gray-400">
                No data available
              </div>
            )}
          </div>
        </div>

        {/* Outcome Predictor */}
        <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200 mb-6">
          {/* Disclaimer */}
          <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-6">
            <div className="flex items-start">
              <AlertTriangle size={20} className="text-yellow-600 mr-3 mt-0.5" />
              <div>
                <h4 className="text-sm font-semibold text-yellow-900 mb-1">
                  ⚠️ EXPERIMENTAL FEATURE - FOR RESEARCH PURPOSES ONLY
                </h4>
                <p className="text-xs text-yellow-800 leading-relaxed">
                  This prediction tool uses machine learning on historical data to identify patterns. 
                  Predictions are statistical patterns, NOT legal advice. Actual case outcomes depend on specific 
                  facts, quality of arguments, and judicial discretion. Do not rely on this for making legal 
                  decisions. Always consult qualified legal professionals for real cases.
                </p>
              </div>
            </div>
          </div>

          <h3 className="text-lg font-semibold text-gray-800 mb-4">Outcome Predictor</h3>
          
          <form onSubmit={handlePredictionSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Category <span className="text-red-500">*</span>
                </label>
                <select
                  value={predictionForm.category}
                  onChange={(e) => setPredictionForm({ ...predictionForm, category: e.target.value })}
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Select Category</option>
                  <option value="Criminal">Criminal</option>
                  <option value="Civil">Civil</option>
                  <option value="Constitutional">Constitutional</option>
                  <option value="Service">Service</option>
                  <option value="Tax">Tax</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Case Type <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  value={predictionForm.case_type}
                  onChange={(e) => setPredictionForm({ ...predictionForm, case_type: e.target.value })}
                  placeholder="e.g., Criminal Appeal"
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Bench Size <span className="text-red-500">*</span>
                </label>
                <input
                  type="number"
                  value={predictionForm.bench_size}
                  onChange={(e) => setPredictionForm({ ...predictionForm, bench_size: parseInt(e.target.value) })}
                  min="1"
                  max="9"
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Year (Optional)
                </label>
                <input
                  type="number"
                  value={predictionForm.year}
                  onChange={(e) => setPredictionForm({ ...predictionForm, year: parseInt(e.target.value) })}
                  placeholder="e.g., 2024"
                  min="2000"
                  max="2030"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div className="text-center">
              <button
                type="submit"
                disabled={predictionLoading}
                className="px-8 py-3 bg-blue-600 text-white font-semibold rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                {predictionLoading ? 'Predicting...' : 'Predict Outcome'}
              </button>
              <p className="text-xs text-gray-500 mt-2">
                By clicking "Predict", you acknowledge this is for educational/research purposes only.
              </p>
            </div>
          </form>

          {/* Prediction Results */}
          {predictionResult && (
            <div className="mt-6 p-6 bg-gray-50 rounded-lg border border-gray-200">
              <h4 className="text-md font-semibold text-gray-800 mb-4">Prediction Results</h4>
              
              {Object.keys(predictionResult.prediction).length > 0 ? (
                <>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                    {Object.entries(predictionResult.prediction).map(([outcome, probability]) => (
                      <div key={outcome} className="bg-white p-4 rounded-lg border border-gray-200">
                        <p className="text-sm text-gray-600 mb-1">
                          {outcome.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                        </p>
                        <p className="text-2xl font-bold text-gray-900">
                          {(probability * 100).toFixed(1)}%
                        </p>
                      </div>
                    ))}
                  </div>

                  <div className="flex items-center justify-between text-sm">
                    <div>
                      <span className="font-medium">Confidence: </span>
                      <span className={`px-2 py-1 rounded font-semibold ${
                        predictionResult.confidence === 'high' ? 'bg-green-100 text-green-800' :
                        predictionResult.confidence === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-red-100 text-red-800'
                      }`}>
                        {predictionResult.confidence.toUpperCase()}
                      </span>
                    </div>
                    <div className="text-gray-600">
                      Based on {predictionResult.similar_cases_count} similar cases
                    </div>
                    <div className="text-gray-600">
                      Model accuracy: {(predictionResult.model_accuracy * 100).toFixed(1)}%
                    </div>
                  </div>

                  <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded text-xs text-yellow-800">
                    {predictionResult.disclaimer}
                  </div>
                </>
              ) : (
                <p className="text-gray-600 text-center">{predictionResult.disclaimer}</p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AnalyticsPage;
