from st_aggrid import (
    AgGrid,
    GridOptionsBuilder,
    GridUpdateMode,
    DataReturnMode,
)

import streamlit as st


def show_table(df, height=420):
    """
    Professional data table using AgGrid.
    """

    if df.empty:
        from components.empty_state import empty_state

        empty_state("No Records", "There is no data to display yet.", "📭")
        return

    gb = GridOptionsBuilder.from_dataframe(df)

    gb.configure_default_column(

        editable=False,

        filter=True,

        sortable=True,

        resizable=True,

        floatingFilter=True,

    )

    gb.configure_pagination(

        enabled=True,

        paginationPageSize=10,

    )

    gb.configure_side_bar()

    gb.configure_selection(

        selection_mode="single",

        use_checkbox=False,

    )

    grid_options = gb.build()

    AgGrid(

        df,

        gridOptions=grid_options,

        height=height,

        fit_columns_on_grid_load=True,

        allow_unsafe_jscode=True,

        enable_enterprise_modules=False,

        data_return_mode=DataReturnMode.FILTERED,

        update_mode=GridUpdateMode.MODEL_CHANGED,

    )