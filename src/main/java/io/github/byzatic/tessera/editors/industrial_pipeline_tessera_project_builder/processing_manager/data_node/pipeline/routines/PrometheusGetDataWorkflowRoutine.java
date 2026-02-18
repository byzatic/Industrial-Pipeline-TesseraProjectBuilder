package io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.processing_manager.data_node.pipeline.routines;

import io.github.byzatic.commons.base_exceptions.OperationIncompleteException;
import io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.catalog_manager.NodeCatalog;
import io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.config_repository.dto.Node;
import io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.processing_manager.shared.pipeline.dto.WorkerDescriptionItem;
import io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.processing_manager.shared.pipeline.dto.WorkerOptionItem;
import io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.processing_manager.shared.storage.NodeRepositoryInterface;
import io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.processing_manager.shared.storage.NodeStorageInterface;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public class PrometheusGetDataWorkflowRoutine {
    private final SupportReasonMessageGenerator reasonMessageGenerator = new SupportReasonMessageGenerator();
    private final SupportVarNameGenerator varNameGenerator = new SupportVarNameGenerator();
    private final SupportDSL supportDSL = new SupportDSL();

    private final NodeRepositoryInterface nodeRepository;

    public PrometheusGetDataWorkflowRoutine(NodeRepositoryInterface nodeRepository) {
        this.nodeRepository = nodeRepository;
    }

    public WorkerDescriptionItem create(NodeCatalog nodeCatalog, Node node) throws OperationIncompleteException {
        try {
            List<WorkerOptionItem> workerOptionItems = new ArrayList<>();

            WorkerOptionItem workerOptionItemPromqlConfigurationDAOfilePath = WorkerOptionItem.newBuilder()
                    .setKey("configurationFilePath")
                    .setValue("${NODE_PATH}/GeneratorConfigurationFile.json")
                    .build();
            workerOptionItems.add(workerOptionItemPromqlConfigurationDAOfilePath);

            WorkerOptionItem workerOptionItemDSLFile = WorkerOptionItem.newBuilder()
                    .setKey("MCg3-WorkflowRoutine-DSL-File")
                    .setValue("${NODE_PATH}/GetData-GetDataWorkflowRoutine.mcg3dsl")
                    .build();
            workerOptionItems.add(workerOptionItemDSLFile);

            WorkerDescriptionItem workerDescriptionItem = WorkerDescriptionItem.newBuilder()
                    .setName("GetDataWorkflowRoutine")
                    .setDescription("get data workflow routine")
                    .setOptions(workerOptionItems)
                    .build();

            String dsl = getDSL(node);
            Path dslFile = nodeCatalog.getConfigurationFilesCatalog().resolve("GetData-GetDataWorkflowRoutine.mcg3dsl");
            supportDSL.writeDsl(dsl, dslFile);

            Path generatorConfigFile = nodeCatalog.getConfigurationFilesCatalog().resolve("GeneratorConfigurationFile.json");
            SupportGeneratorConfigWriter.createConfig(generatorConfigFile, node.getDataName(), "");

            return workerDescriptionItem;
        } catch (Exception e) {
            throw new OperationIncompleteException(e);
        }
    }


    private String getDSL(Node node) {
        String generatorType = node.getDataType();
        String saveStorage = "SELF_DATA_STORAGE";
        NodeStorageInterface storageSelfDataStorage = nodeRepository.getNodeStorage(node.getNodeId(), saveStorage);

        String dsl = "//\n" +
                "// PrometheusGetDataWorkflowRoutine\n" +
                "//\n" +
                "\n" +
                "// get data from Generator\n" +
                "PROCESS FUNCTION GenerateData() RETURN " + generatorType + ";\n" +
                "\n" +
                "// put data to local cross-WorkflowRoutine storage\n" +
                "PUT DATA " + generatorType +
                " TO STORAGE " + saveStorage +
                " MODIFIER local BY DATA ID " + generatorType + ";";

        storageSelfDataStorage.put(generatorType);
        nodeRepository.putNodeStorages(node.getNodeId(), storageSelfDataStorage);

        return dsl;
    }
}
