package io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.project_manager;

import io.github.byzatic.commons.base_exceptions.OperationIncompleteException;

public interface ProjectManagerInterface {
    void create() throws OperationIncompleteException;
}
