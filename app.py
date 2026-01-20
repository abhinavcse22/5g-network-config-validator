"""
5G Digital Twin - Streamlit Dashboard
Interactive visualization for network simulation and strategy comparison
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
import time
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="5G Digital Twin Simulator",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "simulation_results" not in st.session_state:
    st.session_state.simulation_results = []
if "comparison_result" not in st.session_state:
    st.session_state.comparison_result = None
if "metrics_history" not in st.session_state:
    st.session_state.metrics_history = []
if "crew_initialized" not in st.session_state:
    st.session_state.crew_initialized = False


def initialize_crew():
    """Initialize the Digital Twin Crew"""
    if not st.session_state.crew_initialized:
        try:
            from agents.crew import DigitalTwinCrew
            st.session_state.crew = DigitalTwinCrew()
            st.session_state.crew_initialized = True
            return True
        except Exception as e:
            st.error(f"Failed to initialize crew: {e}")
            return False
    return True


def create_metrics_chart(metrics_history):
    """Create time-series chart for metrics"""
    if not metrics_history:
        return None

    df = pd.DataFrame(metrics_history)

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Latency (ms)", "Throughput (Mbps)",
                       "Cell Load (%)", "Connected Users")
    )

    # Latency
    fig.add_trace(
        go.Scatter(y=df["latency_ms"], mode="lines", name="Latency",
                  line=dict(color="#FF6B6B")),
        row=1, col=1
    )
    fig.add_hline(y=50, line_dash="dash", line_color="green",
                 annotation_text="Target", row=1, col=1)
    fig.add_hline(y=80, line_dash="dash", line_color="orange",
                 annotation_text="Warning", row=1, col=1)

    # Throughput
    fig.add_trace(
        go.Scatter(y=df["throughput_mbps"], mode="lines", name="Throughput",
                  line=dict(color="#4ECDC4")),
        row=1, col=2
    )
    fig.add_hline(y=100, line_dash="dash", line_color="green",
                 annotation_text="Target", row=1, col=2)

    # Cell Load
    fig.add_trace(
        go.Scatter(y=df["cell_load_percent"], mode="lines", name="Cell Load",
                  line=dict(color="#45B7D1")),
        row=2, col=1
    )
    fig.add_hline(y=70, line_dash="dash", line_color="green",
                 annotation_text="Optimal", row=2, col=1)
    fig.add_hline(y=85, line_dash="dash", line_color="orange",
                 annotation_text="Warning", row=2, col=1)

    # Connected Users
    fig.add_trace(
        go.Scatter(y=df["connected_users"], mode="lines", name="Users",
                  line=dict(color="#96CEB4")),
        row=2, col=2
    )

    fig.update_layout(height=500, showlegend=False)
    return fig


def create_comparison_chart(rankings):
    """Create bar chart comparing strategy scores"""
    if not rankings:
        return None

    df = pd.DataFrame(rankings)

    fig = go.Figure()

    metrics = ["qos", "efficiency", "resilience", "energy"]
    colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4"]

    for metric, color in zip(metrics, colors):
        fig.add_trace(go.Bar(
            name=metric.title(),
            x=df["strategy_name"],
            y=[r["scores"][metric] for r in rankings],
            marker_color=color,
        ))

    fig.update_layout(
        barmode="group",
        title="Strategy Score Comparison",
        xaxis_title="Strategy",
        yaxis_title="Score",
        height=400,
    )

    return fig


def create_radar_chart(rankings):
    """Create radar chart for strategy comparison"""
    if not rankings or len(rankings) < 1:
        return None

    categories = ["QoS", "Efficiency", "Resilience", "Energy", "QoS"]

    fig = go.Figure()

    colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#DDA0DD"]

    for i, ranking in enumerate(rankings[:5]):  # Max 5 strategies
        scores = ranking["scores"]
        values = [scores["qos"], scores["efficiency"],
                 scores["resilience"], scores["energy"], scores["qos"]]

        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill="toself",
            name=ranking["strategy_name"],
            line_color=colors[i % len(colors)],
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title="Strategy Comparison Radar",
        height=400,
    )

    return fig


# Main App
st.title("🔮 5G-Advanced Digital Twin Simulator")
st.markdown("### Predictive Network Optimization through Simulation")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")

    # Configuration input method
    config_method = st.radio(
        "Configuration Input",
        ["Manual", "From Intent System", "Sample Config"]
    )

    if config_method == "Manual":
        st.subheader("Network Slice")
        slice_type = st.selectbox("Slice Type", ["eMBB", "URLLC", "mMTC"])
        bandwidth = st.slider("Bandwidth (Mbps)", 10, 500, 100)
        latency_target = st.slider("Latency Target (ms)", 1, 100, 50)
        priority = st.slider("Priority", 1, 10, 5)

        base_config = {
            "network_slice": {
                "type": slice_type,
                "allocated_bandwidth": bandwidth,
                "latency_target": latency_target,
                "priority": priority,
            },
            "ran_configuration": {
                "active_cells": 20,
                "mimo_mode": "4x4",
            }
        }

    elif config_method == "From Intent System":
        st.info("Paste configuration from Intent-Based System")
        config_json = st.text_area(
            "Configuration JSON",
            value='{"network_slice": {"type": "eMBB", "allocated_bandwidth": 100}}',
            height=200
        )
        try:
            base_config = json.loads(config_json)
        except:
            base_config = {}
            st.error("Invalid JSON")

    else:  # Sample Config
        sample_configs = {
            "Stadium Event": {
                "network_slice": {
                    "type": "eMBB",
                    "allocated_bandwidth": 300,
                    "latency_target": 40,
                    "priority": 2,
                },
                "ran_configuration": {
                    "active_cells": 35,
                    "mimo_mode": "8x8",
                }
            },
            "Emergency Services": {
                "network_slice": {
                    "type": "URLLC",
                    "allocated_bandwidth": 100,
                    "latency_target": 5,
                    "priority": 1,
                },
                "ran_configuration": {
                    "active_cells": 25,
                    "mimo_mode": "4x4",
                }
            },
            "IoT Deployment": {
                "network_slice": {
                    "type": "mMTC",
                    "allocated_bandwidth": 50,
                    "latency_target": 100,
                    "priority": 8,
                },
                "ran_configuration": {
                    "active_cells": 15,
                    "mimo_mode": "2x2",
                }
            },
        }
        selected_sample = st.selectbox("Select Sample", list(sample_configs.keys()))
        base_config = sample_configs[selected_sample]

    st.divider()

    # Event type selection
    event_type = st.selectbox(
        "Event Type",
        ["normal", "stadium_event", "concert", "emergency",
         "iot_deployment", "healthcare", "gaming"]
    )

    # Simulation parameters
    st.subheader("Simulation Parameters")
    num_strategies = st.slider("Number of Strategies", 2, 5, 3)
    duration_minutes = st.slider("Duration (minutes)", 5, 60, 15)

    st.divider()

    # About section
    with st.expander("ℹ️ About"):
        st.markdown("""
        **5G Digital Twin Simulator**

        This system simulates 5G-Advanced network behavior
        to test optimization strategies before deployment.

        **Features:**
        - Parallel strategy simulation
        - Chaos engineering / failure injection
        - Multi-criteria scoring
        - Confidence-based recommendations

        **3GPP Release 18 Compliant**
        """)

# Main content tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🎯 Strategy Comparison",
    "📊 Live Simulation",
    "🔥 Chaos Testing",
    "📜 Results History"
])

with tab1:
    st.header("Strategy Comparison")
    st.markdown("Compare multiple optimization strategies through parallel simulation")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Current Configuration")
        st.json(base_config)

    with col2:
        st.subheader("Simulation Settings")
        st.metric("Strategies", num_strategies)
        st.metric("Duration", f"{duration_minutes} min")
        st.metric("Event", event_type)

    if st.button("🚀 Run Strategy Comparison", type="primary", use_container_width=True):
        with st.spinner("Running parallel simulations..."):
            if initialize_crew():
                try:
                    # Run quick comparison (faster, no LLM)
                    result = st.session_state.crew.run_quick_comparison(
                        base_config=base_config,
                        event_type=event_type,
                        num_strategies=num_strategies,
                        duration_minutes=duration_minutes
                    )

                    st.session_state.comparison_result = result
                    st.success("Comparison complete!")

                except Exception as e:
                    st.error(f"Simulation failed: {e}")

    # Display results
    if st.session_state.comparison_result:
        result = st.session_state.comparison_result

        st.divider()

        # Winner announcement
        if result.get("winner"):
            winner = result["winner"]
            col1, col2, col3 = st.columns(3)

            with col1:
                st.success(f"🏆 **Winner: {winner.get('strategy_name', 'Unknown')}**")
                st.metric("Overall Score", f"{winner.get('overall_score', 0):.1f}/100")

            with col2:
                st.metric("Avg Latency", f"{winner.get('avg_latency_ms', 0):.1f} ms")
                st.metric("Avg Throughput", f"{winner.get('avg_throughput_mbps', 0):.1f} Mbps")

            with col3:
                confidence = result.get("confidence", 0)
                st.metric("Confidence", f"{confidence:.0%}")
                if confidence < 0.7:
                    st.warning("Low confidence - consider more testing")

        # Recommendation
        if result.get("recommendation"):
            with st.expander("📋 Detailed Recommendation", expanded=True):
                st.markdown(result["recommendation"])

        # Warnings
        if result.get("warnings"):
            with st.expander("⚠️ Warnings"):
                for warning in result["warnings"]:
                    st.warning(warning)

        # Rankings
        if result.get("rankings"):
            st.subheader("Strategy Rankings")

            # Comparison chart
            chart = create_comparison_chart(result["rankings"])
            if chart:
                st.plotly_chart(chart, use_container_width=True)

            # Radar chart
            radar = create_radar_chart(result["rankings"])
            if radar:
                st.plotly_chart(radar, use_container_width=True)

            # Rankings table
            rankings_df = pd.DataFrame([
                {
                    "Rank": r["rank"],
                    "Strategy": r["strategy_name"],
                    "Score": f"{r['overall_score']:.1f}",
                    "QoS": f"{r['scores']['qos']:.1f}",
                    "Efficiency": f"{r['scores']['efficiency']:.1f}",
                    "Resilience": f"{r['scores']['resilience']:.1f}",
                    "Latency": f"{r['key_metrics']['latency_ms']:.1f} ms",
                    "Throughput": f"{r['key_metrics']['throughput_mbps']:.1f} Mbps",
                }
                for r in result["rankings"]
            ])
            st.dataframe(rankings_df, use_container_width=True, hide_index=True)

with tab2:
    st.header("Live Simulation")
    st.markdown("Watch a single simulation run in real-time")

    col1, col2 = st.columns([3, 1])

    with col2:
        run_live = st.button("▶️ Start Simulation", use_container_width=True)
        stop_live = st.button("⏹️ Stop", use_container_width=True)

    if run_live:
        if initialize_crew():
            # Reset metrics history
            st.session_state.metrics_history = []

            # Create placeholders
            metrics_placeholder = st.empty()
            chart_placeholder = st.empty()
            progress_bar = st.progress(0)

            # Run simulation step by step
            crew = st.session_state.crew
            crew.simulator.reset()
            crew.simulator.apply_configuration(base_config)

            if event_type != "normal":
                crew.simulator.start_event(event_type)

            total_steps = duration_minutes * 60 * 10  # 100ms steps
            display_interval = 50  # Update display every 50 steps

            for step in range(total_steps):
                if stop_live:
                    break

                metrics = crew.simulator.step()
                st.session_state.metrics_history.append(metrics.to_dict())

                # Keep only last 500 points
                if len(st.session_state.metrics_history) > 500:
                    st.session_state.metrics_history = st.session_state.metrics_history[-500:]

                if step % display_interval == 0:
                    # Update progress
                    progress_bar.progress(step / total_steps)

                    # Update metrics cards
                    with metrics_placeholder.container():
                        m1, m2, m3, m4 = st.columns(4)
                        with m1:
                            st.metric("Latency", f"{metrics.latency_ms:.1f} ms",
                                     delta=f"{metrics.latency_ms - 50:.1f}")
                        with m2:
                            st.metric("Throughput", f"{metrics.throughput_mbps:.1f} Mbps")
                        with m3:
                            st.metric("Cell Load", f"{metrics.cell_load_percent:.1f}%")
                        with m4:
                            st.metric("Users", f"{metrics.connected_users:,}")

                    # Update chart
                    chart = create_metrics_chart(st.session_state.metrics_history)
                    if chart:
                        chart_placeholder.plotly_chart(chart, use_container_width=True)

                time.sleep(0.01)  # Small delay for visualization

            progress_bar.progress(1.0)
            st.success("Simulation complete!")

    # Show existing metrics if available
    if st.session_state.metrics_history and not run_live:
        chart = create_metrics_chart(st.session_state.metrics_history)
        if chart:
            st.plotly_chart(chart, use_container_width=True)

with tab3:
    st.header("Chaos Engineering")
    st.markdown("Test network resilience with failure injection")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Failure Scenarios")

        from chaos.scenarios import FAILURE_SCENARIOS, SCENARIO_SUITES

        # Scenario selection
        scenario_type = st.radio(
            "Selection Mode",
            ["Individual Scenario", "Scenario Suite"]
        )

        if scenario_type == "Individual Scenario":
            selected_scenario = st.selectbox(
                "Select Scenario",
                list(FAILURE_SCENARIOS.keys()),
                format_func=lambda x: f"{FAILURE_SCENARIOS[x]['name']} ({FAILURE_SCENARIOS[x]['severity']})"
            )

            scenario = FAILURE_SCENARIOS[selected_scenario]
            st.markdown(f"**Description:** {scenario['description']}")
            st.markdown(f"**Severity:** {scenario['severity']}")
            st.markdown("**Expected Impact:**")
            for key, value in scenario["expected_impact"].items():
                st.markdown(f"- {key}: {value}")

        else:
            selected_suite = st.selectbox(
                "Select Suite",
                list(SCENARIO_SUITES.keys())
            )
            st.markdown(f"**Scenarios in suite:** {len(SCENARIO_SUITES[selected_suite])}")
            for s in SCENARIO_SUITES[selected_suite]:
                st.markdown(f"- {FAILURE_SCENARIOS[s]['name']}")

    with col2:
        st.subheader("Run Resilience Test")

        if st.button("🔥 Run Chaos Test", type="primary", use_container_width=True):
            with st.spinner("Running resilience test..."):
                if initialize_crew():
                    try:
                        if scenario_type == "Individual Scenario":
                            # Run single scenario test
                            crew = st.session_state.crew
                            crew.simulator.reset()
                            crew.simulator.apply_configuration(base_config)

                            # Inject failure
                            failure = crew.failure_injector.inject_failure(
                                selected_scenario,
                                crew.simulator.get_state()
                            )

                            # Run simulation
                            result = crew.simulator.run_simulation(
                                duration_minutes=5,
                                inject_failures=False  # We already injected
                            )

                            scored = crew.scoring_engine.score_result(result)

                            st.success("Chaos test complete!")
                            st.json(failure)
                            st.metric("Resilience Score", f"{scored.resilience_score:.1f}/100")

                        else:
                            # Run suite test
                            result = st.session_state.crew.run_resilience_test(
                                config=base_config,
                                failure_suite=selected_suite
                            )
                            st.success("Suite test complete!")
                            st.write(result)

                    except Exception as e:
                        st.error(f"Chaos test failed: {e}")

with tab4:
    st.header("Results History")

    if st.session_state.comparison_result:
        st.subheader("Last Comparison Result")

        result = st.session_state.comparison_result

        # Export button
        if st.button("📥 Export Results (JSON)"):
            st.download_button(
                "Download",
                data=json.dumps(result, indent=2, default=str),
                file_name=f"digital_twin_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

        # Summary statistics
        if result.get("summary"):
            st.subheader("Summary Statistics")
            summary = result["summary"]

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown("**Score Spread**")
                if "score_spread" in summary:
                    st.metric("Best", f"{summary['score_spread'].get('best', 0):.1f}")
                    st.metric("Worst", f"{summary['score_spread'].get('worst', 0):.1f}")

            with col2:
                st.markdown("**Latency**")
                if "latency_comparison" in summary:
                    st.metric("Best", f"{summary['latency_comparison'].get('best_ms', 0):.1f} ms")
                    st.metric("Worst", f"{summary['latency_comparison'].get('worst_ms', 0):.1f} ms")

            with col3:
                st.markdown("**Throughput**")
                if "throughput_comparison" in summary:
                    st.metric("Best", f"{summary['throughput_comparison'].get('best_mbps', 0):.1f} Mbps")
                    st.metric("Worst", f"{summary['throughput_comparison'].get('worst_mbps', 0):.1f} Mbps")

    else:
        st.info("No results yet. Run a strategy comparison to see results here.")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>5G-Advanced Digital Twin Simulator | 3GPP Release 18 Compliant</p>
    <p>Agentic AI for Real-Time Network Optimization</p>
</div>
""", unsafe_allow_html=True)
