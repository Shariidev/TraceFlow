from pathlib import Path

path = Path("app.py")
source = path.read_text(encoding="utf-8")

start = source.index("        result = st.session_state.execution_result")
end = source.index("# -------------------- ARCHIVE --------------------", start)

replacement = '''        result = st.session_state.execution_result

        if result is not None:
            steps = result.steps
            completed = sum(1 for s in steps if s.status == "completed")
            failed = sum(1 for s in steps if s.status == "failed")
            total_duration = sum(
                s.duration_ms or 0 for s in steps
            )

            # Extract useful summary metrics from nested outputs
            def find_value(obj, key):
                if isinstance(obj, dict):
                    if key in obj:
                        return obj[key]
                    for value in obj.values():
                        found = find_value(value, key)
                        if found is not None:
                            return found
                elif isinstance(obj, list):
                    for value in obj:
                        found = find_value(value, key)
                        if found is not None:
                            return found
                return None

            all_outputs = [s.outputs for s in steps]

            def extract(key):
                for output in all_outputs:
                    value = find_value(output, key)
                    if value is not None:
                        return value
                return None

            records = extract("total_feedback")
            if records is None:
                records = extract("row_count")

            avg_rating = extract("average_rating")
            negative = extract("negative_count")

            st.markdown("---")
            st.markdown(
                '<div class="neon-title">WORKFLOW EXECUTION</div>',
                unsafe_allow_html=True,
            )
            st.caption(result.task_description)

            if str(result.status).lower() == "completed":
                st.success("WORKFLOW COMPLETED SUCCESSFULLY")
            else:
                st.warning(f"WORKFLOW STATUS: {result.status}")

            # Summary cards
            metric_cols = st.columns(4)

            metric_cols[0].metric(
                "Steps Completed", f"{completed}/{len(steps)}"
            )
            metric_cols[1].metric(
                "Records Processed",
                records if records is not None else "—",
            )
            metric_cols[2].metric(
                "Average Rating",
                f"{avg_rating}/5" if avg_rating is not None else "—",
            )
            metric_cols[3].metric(
                "Negative Feedback",
                negative if negative is not None else "—",
            )

            st.markdown("### EXECUTION OVERVIEW")

            # Readable table-like rows with selectable step buttons
            st.markdown(
                """
                <style>
                .tf-row {
                    padding: 12px 10px;
                    border-bottom: 1px solid rgba(0,217,255,0.18);
                    font-size: 17px;
                }
                .tf-heading {
                    color: #00D9FF;
                    font-weight: 800;
                    font-size: 17px;
                    padding-bottom: 10px;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )

            header = st.columns([3, 1.5, 3])
            header[0].markdown("**WORKFLOW STEP**")
            header[1].markdown("**STATUS**")
            header[2].markdown("**RESULT**")

            readable_names = {
                "load_dataset": "Load Dataset",
                "validate_data": "Validate Data",
                "categorize_feedback": "Categorize Feedback",
                "calculate_statistics": "Calculate Statistics",
            }

            def readable_name(step):
                return readable_names.get(
                    step.tool_name,
                    step.name.replace("_", " ").title()
                )

            def result_summary(step):
                output = step.outputs
                if isinstance(output, dict):
                    message = output.get("message")
                    if message:
                        return str(message)

                    if output.get("row_count") is not None:
                        return f'{output["row_count"]} records processed'

                    if output.get("total_feedback") is not None:
                        return f'{output["total_feedback"]} feedback records analyzed'

                    if output.get("category_counts") is not None:
                        return "Feedback categories generated"

                summaries = {
                    "load_dataset": "Dataset loaded successfully",
                    "validate_data": "Data validation completed",
                    "categorize_feedback": "Feedback categories generated",
                    "calculate_statistics": "Statistics calculated",
                }
                return summaries.get(
                    step.tool_name,
                    step.description
                )

            for index, step in enumerate(steps):
                row = st.columns([3, 1.5, 3])

                row[0].markdown(
                    f"**{index + 1}. {readable_name(step)}**"
                )

                row[1].markdown(
                    f"🟢 **{str(step.status).upper()}**"
                    if step.status == "completed"
                    else f"🔴 **{str(step.status).upper()}**"
                )

                row[2].markdown(result_summary(step))

                if st.button(
                    f"⌄ Inspect Step {index + 1}",
                    key=f"inspect_step_{result.workflow_id}_{step.step_id}",
                    use_container_width=True,
                ):
                    st.session_state.selected_execution_step = (
                        result.workflow_id, step.step_id
                    )

            # Default selected step
            selection_key = "selected_execution_step"
            if (
                selection_key not in st.session_state
                or st.session_state[selection_key][0] != result.workflow_id
            ):
                st.session_state[selection_key] = (
                    result.workflow_id, steps[0].step_id
                )

            selected_id = st.session_state[selection_key][1]
            selected_step = next(
                (s for s in steps if s.step_id == selected_id),
                steps[0],
            )

            st.markdown("---")
            st.markdown("### ◈ STEP INSPECTOR")

            st.markdown(
                f"## {readable_name(selected_step)}"
            )

            st.markdown(
                f"**Status:** {str(selected_step.status).upper()}"
            )

            detail_cols = st.columns(3)
            detail_cols[0].metric(
                "Execution Time",
                f"{selected_step.duration_ms or 0} ms"
            )
            detail_cols[1].metric(
                "Attempt",
                selected_step.attempt or 1
            )
            detail_cols[2].metric(
                "Step Number",
                f"{steps.index(selected_step) + 1}/{len(steps)}"
            )

            st.markdown("#### WHAT THIS STEP DID")
            st.write(selected_step.description)

            st.markdown("#### DATA FLOW")

            step_index = steps.index(selected_step)

            upstream = (
                [s.name for s in steps[:step_index]]
                if step_index > 0 else []
            )
            downstream = (
                [s.name for s in steps[step_index + 1:]]
                if step_index < len(steps) - 1 else []
            )

            flow_cols = st.columns(3)

            with flow_cols[0]:
                st.markdown("**INPUT FROM**")
                st.write(upstream if upstream else "Initial input")

            with flow_cols[1]:
                st.markdown("**CURRENT STEP**")
                st.info(readable_name(selected_step))

            with flow_cols[2]:
                st.markdown("**OUTPUT TO**")
                st.write(downstream if downstream else "Final output")

            st.markdown("#### STEP OUTPUT")

            output = selected_step.outputs

            if isinstance(output, dict):
                # Hide large raw dataset from the primary view
                clean_output = {
                    k: v for k, v in output.items()
                    if k != "data"
                }
                if clean_output:
                    st.json(clean_output)
                elif output:
                    st.success("Output successfully produced.")
                else:
                    st.info("No output returned.")
            elif output is not None:
                st.write(output)
            else:
                st.info("No output returned.")

            if selected_step.error_message:
                st.error(selected_step.error_message)

            with st.expander("⌘ TECHNICAL EXECUTION DETAILS"):
                st.markdown("**Tool / Function**")
                st.code(selected_step.tool_name)

                st.markdown("**Step ID**")
                st.code(selected_step.step_id)

                st.markdown("**Dependencies**")
                st.write(
                    selected_step.depends_on
                    if selected_step.depends_on else "None"
                )

                st.markdown("**Raw Inputs**")
                st.json(selected_step.inputs or {})

                st.markdown("**Complete Raw Output**")
                st.json(selected_step.outputs)

                st.markdown("**Execution Timing**")
                st.write(selected_step.duration_ms)

                st.markdown("**Attempt Number**")
                st.write(selected_step.attempt)

                if selected_step.error_message:
                    st.markdown("**Error Details**")
                    st.code(selected_step.error_message)

            st.caption(
                f"Total execution time across recorded steps: "
                f"{total_duration} ms"
            )


'''

path.write_text(source[:start] + replacement + source[end:], encoding="utf-8")

print("EXECUTION UI REDESIGN PATCH APPLIED SUCCESSFULLY")
